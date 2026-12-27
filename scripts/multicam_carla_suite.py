"""Run the frozen CARLA acceptance matrix. No downloads, no Git, localhost only.
All planned cases count; interrupted/missing cases cannot count as success.
"""
import argparse,json,shutil,time
from pathlib import Path
from aether_adas.research.modules.m01_multicam_slam.carla_runner import capture,evaluate
from aether_adas.research.modules.m05_simulation.recording import write_json

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--out',required=True);p.add_argument('--plan',default='configs/research/multicam_carla_matrix.json');p.add_argument('--gate',default='configs/research/multicam_carla_gate.json');p.add_argument('--dedicated',action='store_true');p.add_argument('--port',type=int,default=2000);p.add_argument('--live',action='store_true');a=p.parse_args()
    if not a.dedicated:p.error('requires a dedicated local CARLA server and explicit --dedicated')
    plan=json.loads(Path(a.plan).read_text());cfg=json.loads(Path(a.gate).read_text());out=Path(a.out);out.mkdir(parents=True,exist_ok=False);cases=plan['cases'];results=[]
    write_json(out/'frozen_plan.json',plan);write_json(out/'frozen_gate.json',cfg)
    def summary():
        n=len(cases);good=sum(r.get('gate_passed',False) for r in results);return {'planned':n,'completed':len(results),'passed':good,'success_rate':good/n,'threshold':.9,'gate_passed':len(results)==n and good/n>=.9,'execution_mode':'live_capture' if a.live else 'offline_replay','results':results,'note':'CARLA localization gate only; not real-world safety or route completion'}
    for i,case in enumerate(cases):
        run=out/f'{i:02d}_{case["town"]}_{case["weather"]}_{case["seed"]}'
        # Reserve at least twice the uncompressed image payload plus 1 GiB for safety.
        needed=2*4*320*192*3*case['frames']+1024**3
        if shutil.disk_usage(out).free<needed:
            results.append({'case':case,'gate_passed':False,'error':'insufficient free disk'});write_json(out/'summary.json',summary());continue
        try:
            capture(run,**case,dedicated=True,port=a.port,live=a.live);r=evaluate(run,run/'evaluation',cfg,use_live=a.live);results.append({'case':case,**r})
        except Exception as e:results.append({'case':case,'gate_passed':False,'error':str(e)})
        write_json(out/'summary.json',summary());print(json.dumps(results[-1]),flush=True)
    print(json.dumps(summary(),indent=2));return 0 if summary()['gate_passed'] else 2
if __name__=='__main__':raise SystemExit(main())
