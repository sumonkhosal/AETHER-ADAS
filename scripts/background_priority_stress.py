from concurrent.futures import ProcessPoolExecutor,as_completed
from pathlib import Path
import argparse,json,cv2,numpy as np
from aether_adas.research.modules.m01_multicam_slam.robust import BackgroundPrioritySLAM as MultiCameraSLAM
from aether_adas.research.modules.m01_multicam_slam.synthetic import turning_sequence
from aether_adas.research.core import se3_inv,se3_log

def one(case,cfg,out):
    cv2.setNumThreads(1);cv2.setRNGSeed(123);slam=MultiCameraSLAM();rows=[];truth={}
    for i,t,im,T in turning_sequence(case['seed'],cfg['frames'],case['condition']):
        e=slam.step(i,t,im);truth[i]=T;d={'seq':i,'state':e.state,'pose':None if e.T_map_base is None else e.T_map_base.tolist(),'truth':T.tolist(),**e.diagnostics};d['success']=False
        if e.T_map_base is not None:
            E=e.T_map_base;d['position_error_m']=float(np.linalg.norm(E[:3,3]-T[:3,3]));d['rotation_error_deg']=float(np.linalg.norm(se3_log(se3_inv(T)@E)[3:])*180/np.pi);d['success']=d['position_error_m']<=cfg['maximum_frame_translation_error_m'] and d['rotation_error_deg']<=cfg['maximum_frame_rotation_error_deg']
        rows.append(d)
    a=[d for d in rows if d['pose'] is not None];n=len(rows);success=sum(d['success'] for d in rows)/n;r={**case,'frames':n,'success_fraction':success,'coverage':len(a)/n,'online_position_rmse_m':float(np.sqrt(np.mean([d['position_error_m']**2 for d in a]))) if a else None,'online_rotation_rmse_deg':float(np.sqrt(np.mean([d['rotation_error_deg']**2 for d in a]))) if a else None,'loops':slam.loop_count,'recoveries':slam.recoveries,'p95_ms':float(np.percentile([d['latency_ms'] for d in rows],95)),'passed':success>=cfg['minimum_success_frame_fraction'] and slam.loop_count>=cfg['minimum_loops']};p=Path(out)/case['condition'];p.mkdir();(p/'frames.json').write_text(json.dumps(rows,indent=2));(p/'metrics.json').write_text(json.dumps(r,indent=2));return r

def main():
    p=argparse.ArgumentParser();p.add_argument('--out',required=True);p.add_argument('--config',default='configs/research/multicam_slam_stress.json');a=p.parse_args();cfg=json.loads(Path(a.config).read_text());out=Path(a.out);out.mkdir(parents=True,exist_ok=False);r=[]
    with ProcessPoolExecutor(max_workers=3) as pool:
        f={pool.submit(one,c,cfg,str(out)):c for c in cfg['cases']}
        for x in as_completed(f):
            try:d=x.result()
            except Exception as e:d={**f[x],'passed':False,'exception':repr(e)}
            r.append(d);print(json.dumps(d),flush=True);(out/'results.json').write_text(json.dumps(r,indent=2))
    (out/'summary.json').write_text(json.dumps({'evidence':'E1_synthetic_not_CARLA','config':cfg,'passed':sum(x['passed'] for x in r),'total':len(r),'results':r},indent=2))
if __name__=='__main__':main()
