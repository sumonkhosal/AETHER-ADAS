"""One isolated simulation experiment. Uses the real existing hybrid pipeline.
Default CARLA mode is observation-only. Separate opt-in pilot is unverified. Fixture is explicit E1, never a CARLA substitute.
"""
import argparse, csv, json, shutil, time, traceback
from pathlib import Path
import cv2
from aether_adas.research.api.simcenter_contract import Experiment,atomic_json,load_json,probe_client,storage_required,apply_fault,validate_endpoints
from scripts.hybrid_run import ROOT,factory,metrics,carla_gate,save_preview
from aether_adas.research.modules.hybrid import HybridPipeline
from aether_adas.research.modules.m01_multicam_slam.carla_runner import capture,Writer,Recording
from aether_adas.research.modules.m01_multicam_slam import Rig
from aether_adas.research.modules.m01_multicam_slam.synthetic import sequence

class Cancelled(Exception):pass

def run(folder,port=2000,xodr=None,start=None,goal=None):
    folder=Path(folder);cfg=Experiment.model_validate(load_json(folder/'request.json'));rig=Rig();rows=[];out=folder/'results';out.mkdir();(out/'preview').mkdir();state={'state':'STARTING','source':cfg.source,'profile':cfg.profile,'requested_frames':cfg.frames,'processed':0,'captured':0,'driver':('AETHER experimental low-speed pilot' if cfg.driver=='aether_pilot' else 'CARLA Traffic Manager') if cfg.source=='carla' else 'prescribed analytical trajectory','gate_passed':False,'latest':None,'run_id':folder.name}
    def update(**kw):
        state.update(kw);atomic_json(folder/'status.json',state)
    def checkpoint():
        if (folder/'stop.request').exists():raise Cancelled('operator stopped experiment')
        if (folder/'pause.request').exists():
            previous=state['state'];update(state='PAUSED')
            while (folder/'pause.request').exists():
                if (folder/'stop.request').exists():raise Cancelled('operator stopped experiment')
                time.sleep(.1)
            update(state=previous)
    try:
        update()
        if shutil.disk_usage(folder).free<storage_required(cfg.frames,rig.width,rig.height):raise RuntimeError('insufficient free disk for recording')
        if cfg.source=='carla':
            pre=probe_client(port);atomic_json(folder/'preflight.json',pre)
            if not pre['connected']:raise RuntimeError(pre.get('reason','CARLA unavailable'))
            if cfg.town=='Hannover-Braunschweig' and not xodr:raise RuntimeError('local imported OpenDRIVE file required; see README_SIMULATION_CENTER.md')
            if cfg.town!='Hannover-Braunschweig' and cfg.town not in pre.get('maps',[]):raise RuntimeError('requested CARLA town unavailable')
        config=load_json(ROOT/'configs/research/hybrid_background_profile.json');atomic_json(folder/'pipeline_config.json',config)
        frozen=load_json(ROOT/'configs/research/multicam_carla_gate.json');gate={'minimum_frame_success':frozen['minimum_success_rate'],'maximum_frame_translation_error_m':frozen['max_frame_position_error_m'],'maximum_frame_rotation_error_deg':frozen['max_frame_rotation_error_deg'],'frames':frozen['minimum_frames']}
        if cfg.source=='fixture':gate={'minimum_frame_success':.9,'maximum_frame_translation_error_m':.5,'maximum_frame_rotation_error_deg':3.,'frames':cfg.frames}
        atomic_json(folder/'thresholds.json',gate);cv2.setNumThreads(1);cv2.setRNGSeed(123)
        pipeline=None
        def process(seq,stamp,images):
            nonlocal pipeline
            checkpoint()
            if pipeline is None:pipeline=HybridPipeline(rig,run_id=folder.name,source='carla_recorded' if cfg.source=='carla' else 'synthetic_analytic',**factory(config,approved=cfg.approve_models,profile=cfg.profile))
            r,art=pipeline.step(seq,stamp,images);rows.append(r)
            # Never display a stale image as the current frame. The manifest lists only this frame's files.
            save_preview(out/'preview',seq,images,art);files=sorted(p.name for p in (out/'preview').glob(f'{seq:08d}_*.jpg'))
            atomic_json(out/'latest.json',{'seq':seq,'stamp_ns':str(stamp),'images':files,'state':r['slam_state'],'pose':r['pose'],'health':r['health'],'risk':r['risk'],'timing_ms':r['timing_ms'],'cameras':r['cameras'],'detections':sum(x.get('detections',0) for x in r['detection_status'].values()),'depth_valid_fraction':r['depth_valid_fraction'],'bev_unknown_fraction':r['bev_unknown_fraction'],'trajectory':[[float(x['pose'][0][3]),float(x['pose'][1][3])] if x['pose'] is not None else None for x in rows]})
            with (out/'predictions.jsonl').open('a',encoding='utf-8') as fp:fp.write(json.dumps(r,allow_nan=False)+'\n')
            update(processed=len(rows),latest=seq)
            return r
        def observed(seq,stamp,images):
            update(captured=state['captured']+1)
            if cfg.mode=='live':process(seq,stamp,images)
        def fault(i,images):return apply_fault(i,images,cfg.frames,cfg.fault)
        nav_result=None
        update(state='CAPTURING')
        if cfg.source=='fixture':
            w=Writer(folder/'record',rig,'synthetic_analytic',{'generator':'independent_analytic_scene','seed':cfg.seed,'condition':cfg.fault,'requested_frames':cfg.frames})
            for i,t,images,T in sequence(cfg.seed,cfg.frames,'clear',rig):
                checkpoint();images=fault(i,images);w.add(i,t,images,T);observed(i,t,images)
            w.close()
        elif cfg.driver=='aether_pilot':
            from aether_adas.research.modules.navigation.carla_pilot import run_pilot
            def pilot_observed(seq,stamp,images):
                update(captured=state['captured']+1);return process(seq,stamp,images)
            nav_result=run_pilot(folder/'record',town=cfg.town,seed=cfg.seed,frames=cfg.frames,port=port,rig=rig,dedicated=cfg.dedicated,approved=cfg.approve_experimental,observer=pilot_observed,checkpoint=checkpoint)
        else:
            kwargs={}
            if cfg.town=='Hannover-Braunschweig':
                start,goal=validate_endpoints(start,goal);kwargs=dict(xodr=xodr,start=start,goal=goal)
            capture(folder/'record',town=cfg.town,weather=cfg.weather,seed=cfg.seed,frames=cfg.frames,traffic=cfg.traffic,port=port,rig=rig,dedicated=True,observer=observed,checkpoint=checkpoint,observation_filter=fault,**kwargs)
        rec=Recording(folder/'record')
        if cfg.mode=='record_replay':
            update(state='REPLAYING')
            for seq,t,im in rec.observations():process(seq,t,im)
        checkpoint();update(state='EVALUATING')
        expected=[(x['seq'],str(x['stamp_ns'])) for x in rec.meta['frames']]
        if not rec.meta['complete'] or (cfg.driver!='aether_pilot' and len(expected)!=cfg.frames) or not expected or expected!=[(r['seq'],str(r['stamp_ns'])) for r in rows]:raise RuntimeError('incomplete or misaligned observation accounting')
        result=metrics(rec,rows,gate,cfg.profile);result['carla_acceptance_gate']=carla_gate(result,rec,frozen);result['scenario_pass']=result['carla_acceptance_gate'] if cfg.source=='carla' else result['pose_threshold_pass'];result['scope']='localization only, not autonomous driving';result['requested_frames']=cfg.frames;result['fault']=cfg.fault
        if nav_result is not None:
            result['navigation_pilot']=nav_result;result['scenario_pass']=nav_result['passed'];result['scope']=nav_result['scope'];result['carla_acceptance_gate']=False
        atomic_json(out/'metrics.json',result);atomic_json(out/'frames.json',rows)
        with (out/'metrics_frames.csv').open('w',newline='',encoding='utf-8') as fp:
            fields=['seq','stamp_ns','slam_state','success','position_error_m','rotation_error_deg','total_ms'];csv_writer=csv.DictWriter(fp,fieldnames=fields);csv_writer.writeheader()
            for r in rows:csv_writer.writerow({**{k:r.get(k) for k in fields[:-1]},'total_ms':r['timing_ms']['total']})
        pipeline.slam.save_map(out/'map');update(state='COMPLETED',gate_passed=result['scenario_pass'],result=result)
    except Cancelled as exc:update(state='CANCELLED',reason=str(exc));return 2
    except Exception as exc:
        (folder/'error.txt').write_text(traceback.format_exc(),encoding='utf-8');update(state='BLOCKED' if state['captured']==0 else 'FAILED',reason=str(exc));return 2
    return 0

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--folder',required=True);p.add_argument('--port',type=int,default=2000);p.add_argument('--xodr');p.add_argument('--start',type=float,nargs=2);p.add_argument('--goal',type=float,nargs=2);a=p.parse_args();raise SystemExit(run(a.folder,a.port,a.xodr,a.start,a.goal))
