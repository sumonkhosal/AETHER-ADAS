from pathlib import Path
import argparse,json,time,platform
import cv2,numpy as np
from aether_adas.research.modules.m01_multicam_slam.engine import MultiCameraSLAM
from aether_adas.research.modules.m01_multicam_slam.synthetic import sequence
from aether_adas.research.core import se3_inv,se3_log

def run_one(seed,condition,cfg):
    cv2.setNumThreads(1);cv2.setRNGSeed(123);slam=MultiCameraSLAM();truth={};rows=[];online=[];begin=time.perf_counter()
    for seq,stamp,images,T in sequence(seed,cfg['frames'],condition):
        truth[seq]=T;e=slam.step(seq,stamp,images);rows.append({'seq':seq,'state':e.state,**e.diagnostics});online.append(None if e.T_map_base is None else e.T_map_base.copy())
    es=slam.corrected_trajectory();errors=[se3_log(se3_inv(truth[i])@T) for i,t,T,s in es if T is not None];trans=[np.linalg.norm(T[:3,3]-truth[i][:3,3]) for i,t,T,s in es if T is not None];rot=[np.linalg.norm(e[3:])*180/np.pi for e in errors];coverage=len(errors)/cfg['frames'];two=sum(r.get('views_used',0)>=2 for r in rows)/cfg['frames'];rmse=lambda a:float(np.sqrt(np.mean(np.square(a)))) if a else None
    result=dict(seed=seed,condition=condition,coverage=coverage,translation_rmse_m=rmse(trans),rotation_rmse_deg=rmse(rot),two_view_fraction=two,loops=slam.loop_count,recoveries=slam.recoveries,map_points=len(slam.map_points()),keyframes=len(slam.keyframes),p95_ms=float(np.percentile([r['latency_ms'] for r in rows],95)),wall_s=time.perf_counter()-begin)
    result['online_translation_rmse_m']=rmse([np.linalg.norm(T[:3,3]-truth[i][:3,3]) for i,T in enumerate(online) if T is not None]);result['online_rotation_rmse_deg']=rmse([np.linalg.norm(se3_log(se3_inv(truth[i])@T)[3:])*180/np.pi for i,T in enumerate(online) if T is not None]);result['stage_p95_ms']={k:float(np.percentile([r[k] for r in rows],95)) for k in ('feature_ms','ba_ms','loop_ms')};result['local_ba_accepted']=sum(r.get('local_ba')=='accepted' for r in rows)
    if condition=='blackout':result['passed']=all(rows[i]['state']=='LOST' for i in (11,12,13)) and any(rows[i]['state']=='RELOCALIZED' for i in range(14,17)) and result['translation_rmse_m'] is not None and result['translation_rmse_m']<=cfg['maximum_unaligned_translation_rmse_m']
    else:result['passed']=coverage>=cfg['minimum_nominal_frame_coverage'] and result['translation_rmse_m'] is not None and result['translation_rmse_m']<=cfg['maximum_unaligned_translation_rmse_m'] and result['rotation_rmse_deg']<=cfg['maximum_rotation_rmse_deg'] and (condition=='front_dropout' or two>=cfg['minimum_two_view_fraction_clear']) and slam.loop_count>=1
    result['passed']=bool(result['passed'] and result['online_translation_rmse_m'] is not None and result['online_translation_rmse_m']<=cfg['maximum_unaligned_translation_rmse_m'] and result['online_rotation_rmse_deg']<=cfg['maximum_rotation_rmse_deg']);return result,rows,slam,truth

def main():
    p=argparse.ArgumentParser();p.add_argument('--out',required=True);p.add_argument('--config',default='configs/research/multicam_slam_pilot.json');p.add_argument('--quick',action='store_true');a=p.parse_args();cfg=json.loads(Path(a.config).read_text());out=Path(a.out);out.mkdir(parents=True,exist_ok=False);cv2.setNumThreads(1);cv2.setRNGSeed(123)
    cases=[(s,c) for s in cfg['nominal_seeds'] for c in cfg['conditions']]+[(s,'blackout') for s in cfg['fault_seeds']];cases=cases[:1] if a.quick else cases;results=[]
    for seed,condition in cases:
        r,rows,slam,truth=run_one(seed,condition,cfg);results.append(r);print(json.dumps(r),flush=True);d=out/f'{seed}_{condition}';d.mkdir();(d/'frames.json').write_text(json.dumps(rows,indent=2));(d/'trajectory.json').write_text(json.dumps([{'seq':i,'state':s,'estimate':None if T is None else T.tolist(),'truth':truth[i].tolist()} for i,t,T,s in slam.corrected_trajectory()]));
        if len(results)==1:slam.save_map(d/'map')
        (out/'results.json').write_text(json.dumps(results,indent=2))
    nominal=[r for r in results if r['condition']!='blackout'];fault=[r for r in results if r['condition']=='blackout'];summary={'evidence':'E1_synthetic_analytic_not_CARLA','config':cfg,'quick':a.quick,'nominal_passed':sum(r['passed'] for r in nominal),'nominal_total':len(nominal),'fault_passed':sum(r['passed'] for r in fault),'fault_total':len(fault),'carla_success_rate':None,'environment':{'python':platform.python_version(),'opencv':cv2.__version__,'numpy':np.__version__},'gate_passed':not a.quick and sum(r['passed'] for r in nominal)/len(nominal)>=cfg['minimum_nominal_experiment_pass_fraction'] and all(r['passed'] for r in fault)};(out/'summary.json').write_text(json.dumps(summary,indent=2));print(json.dumps(summary),flush=True)
if __name__=='__main__':main()
