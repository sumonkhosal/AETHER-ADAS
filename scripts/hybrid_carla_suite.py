"""Frozen 20-case CARLA acceptance matrix for actual YOLO/DAV2/SLAM/BEV runtime.
Observation only: CARLA Traffic Manager drives. All failures and missing frames count.
Default record/replay avoids concurrent rendering+models on weak GPUs. --live runs
hybrid processing inside synchronous acquisition; wall-clock FPS may be slower than sim time.
"""
import argparse,json,shutil,traceback
from pathlib import Path
import cv2
from scripts.hybrid_run import ROOT,factory,run,metrics,carla_gate,save_preview
from aether_adas.research.modules.hybrid import HybridPipeline
from aether_adas.research.modules.m01_multicam_slam import Rig
from aether_adas.research.modules.m01_multicam_slam.carla_runner import capture,Recording
from aether_adas.research.modules.m05_simulation.map_import import require_carla
from aether_adas.research.modules.m05_simulation.recording import write_json


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--out',required=True);p.add_argument('--dedicated',action='store_true');p.add_argument('--approve-local-models',action='store_true');p.add_argument('--live',action='store_true');p.add_argument('--port',type=int,default=2000);p.add_argument('--profile',default=str(ROOT/'configs/research/hybrid_profile.json'));p.add_argument('--plan',default=str(ROOT/'configs/research/multicam_carla_matrix.json'));a=p.parse_args()
    if not a.dedicated or not a.approve_local_models:p.error('explicit dedicated local server and model approval required')
    out=Path(a.out);out.mkdir(parents=True,exist_ok=False);plan=json.loads(Path(a.plan).read_text());cfg=json.loads(Path(a.profile).read_text());gate=json.loads((ROOT/'configs/research/multicam_carla_gate.json').read_text());write_json(out/'frozen_plan.json',plan);write_json(out/'frozen_gate.json',gate);write_json(out/'profile.json',cfg)
    results=[];cases=plan['cases'];thresholds={'minimum_frame_success':gate['minimum_success_rate'],'maximum_frame_translation_error_m':gate['max_frame_position_error_m'],'maximum_frame_rotation_error_deg':gate['max_frame_rotation_error_deg'],'frames':gate['minimum_frames']}
    def summary():
        n=len(cases);good=sum(r.get('gate_passed',False) for r in results);return {'planned':n,'completed':len(results),'passed':good,'success_rate':good/n,'threshold':.9,'gate_passed':len(results)==n and good/n>=.9,'mode':'live_capture' if a.live else 'record_replay','results':results,'note':'Simulator localization acceptance only; not road safety or autonomous route completion.'}
    try:require_carla()
    except Exception as exc:
        write_json(out/'summary.json',{**summary(),'blocked':True,'reason':str(exc)});print('BLOCKED:',exc);return 2
    for i,case in enumerate(cases):
        folder=out/f'{i:02d}_{case["town"]}_{case["weather"]}_{case["seed"]}';folder.mkdir();recpath=folder/'record';resultpath=folder/'results'
        try:
            if shutil.disk_usage(out).free<2*4*320*192*3*case['frames']+1024**3:raise RuntimeError('insufficient recording storage')
            if a.live:
                rig=Rig();pipeline=HybridPipeline(rig,run_id=folder.name,source='carla_recorded',**factory(cfg,approved=True));rows=[];resultpath.mkdir();(resultpath/'preview').mkdir()
                cv2.setNumThreads(1);cv2.setRNGSeed(123)
                def observer(seq,stamp,images):
                    row,art=pipeline.step(seq,stamp,images);rows.append(row)
                    if len(rows)%10==1:save_preview(resultpath/'preview',seq,images,art)
                capture(recpath,**case,rig=rig,dedicated=True,port=a.port,observer=observer);rec=Recording(recpath);r=metrics(rec,rows,thresholds,'hybrid_live');write_json(resultpath/'frames.json',rows);pipeline.slam.save_map(resultpath/'map')
            else:
                capture(recpath,**case,dedicated=True,port=a.port);r=run(recpath,resultpath,cfg,thresholds,profile='hybrid',approved=True,preview_stride=10);rec=Recording(recpath)
            r['carla_acceptance_gate']=carla_gate(r,rec,gate);write_json(resultpath/'metrics.json',r);results.append({'case':case,'gate_passed':r['carla_acceptance_gate'],**r})
        except Exception as exc:
            (folder/'error.txt').write_text(traceback.format_exc());results.append({'case':case,'gate_passed':False,'error':str(exc)})
        write_json(out/'summary.json',summary());print(json.dumps(results[-1]),flush=True)
    return 0 if summary()['gate_passed'] else 2
if __name__=='__main__':raise SystemExit(main())
