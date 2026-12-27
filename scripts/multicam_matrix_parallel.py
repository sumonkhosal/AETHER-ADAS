"""Run frozen pilot matrix with independently seeded worker processes."""
from concurrent.futures import ProcessPoolExecutor,as_completed
from pathlib import Path
import argparse,json,platform,cv2,numpy as np
from .multicam_slam_benchmark import run_one

def worker(seed,condition,cfg,out):
    r,rows,slam,truth=run_one(seed,condition,cfg);d=Path(out)/f'{seed}_{condition}';d.mkdir();(d/'frames.json').write_text(json.dumps(rows,indent=2));(d/'trajectory.json').write_text(json.dumps([{'seq':i,'state':s,'estimate':None if T is None else T.tolist(),'truth':truth[i].tolist()} for i,t,T,s in slam.corrected_trajectory()]));
    if seed==cfg['nominal_seeds'][0] and condition=='clear':slam.save_map(d/'map')
    return r

def main():
    p=argparse.ArgumentParser();p.add_argument('--out',required=True);p.add_argument('--workers',type=int,default=3);p.add_argument('--config',default='configs/research/multicam_slam_pilot.json');a=p.parse_args();cfg=json.loads(Path(a.config).read_text());out=Path(a.out);out.mkdir(parents=True,exist_ok=False);cases=[(s,c) for s in cfg['nominal_seeds'] for c in cfg['conditions']]+[(s,'blackout') for s in cfg['fault_seeds']];results=[]
    with ProcessPoolExecutor(max_workers=a.workers) as pool:
        fs={pool.submit(worker,s,c,cfg,str(out)):(s,c) for s,c in cases}
        for f in as_completed(fs):
            s,c=fs[f]
            try:r=f.result()
            except Exception as e:r={'seed':s,'condition':c,'passed':False,'exception':repr(e)}
            results.append(r);print(json.dumps(r),flush=True);(out/'results.json').write_text(json.dumps(results,indent=2))
    nominal=[r for r in results if r['condition']!='blackout'];fault=[r for r in results if r['condition']=='blackout'];summary={'evidence':'E1_synthetic_analytic_not_CARLA','config':cfg,'workers':a.workers,'latency_note':'Concurrent workers; not real-time single-process throughput','nominal_passed':sum(r['passed'] for r in nominal),'nominal_total':len(nominal),'fault_passed':sum(r['passed'] for r in fault),'fault_total':len(fault),'carla_success_rate':None,'environment':{'python':platform.python_version(),'opencv':cv2.__version__,'numpy':np.__version__},'gate_passed':sum(r['passed'] for r in nominal)/len(nominal)>=cfg['minimum_nominal_experiment_pass_fraction'] and all(r['passed'] for r in fault)};(out/'summary.json').write_text(json.dumps(summary,indent=2));print(json.dumps(summary),flush=True)
if __name__=='__main__':main()
