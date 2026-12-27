"""Independent noisy planar target fixture; test tracking, not visual detection."""
import json,argparse
from pathlib import Path
import numpy as np
from scipy.stats import norm
from aether_adas.research.modules.situation.core import PositionObservation,PlanarTracker,conditional_cv_risk

def main():
    p=argparse.ArgumentParser();p.add_argument('--out',required=True);a=p.parse_args();out=Path(a.out);out.mkdir(parents=True,exist_ok=False);results=[]
    for seed in range(10):
        rng=np.random.default_rng(seed);trk=PlanarTracker();err=[];vel=[];nis=[];ids=[]
        for i in range(100):
            t=i*.1;truth=np.array([2+.8*t,1-.2*t,.8,-.2]);obs=PositionObservation(tuple(truth[:2]+rng.normal(0,.15,2)),'car','fixture',((.0225,0),(0,.0225)));r=trk.step(i*100_000_000,[obs]);ids.extend(x['id'] for x in r)
            if i>=10 and len(r)==1:
                x=np.array(r[0]['state']);P=np.array(r[0]['covariance']);e=x-truth;err.append(np.linalg.norm(e[:2]));vel.append(np.linalg.norm(e[2:]));nis.append(float(e@np.linalg.solve(P,e)))
        results.append({'seed':seed,'position_rmse_m':float(np.sqrt(np.mean(np.square(err)))),'velocity_rmse_mps':float(np.sqrt(np.mean(np.square(vel)))),'mean_nees_4d':float(np.mean(nis)),'id_count':len(set(ids)),'evaluated_frames':len(err)})
    P=np.zeros((8,8));P[4,4]=.25;r=conditional_cv_risk(np.zeros(4),np.array([1.5,0,0,0]),P,[1,1],samples=30000);r['analytic_reference']=float(norm.cdf(-1)-norm.cdf(-5));r['absolute_error']=abs(r['probability']-r['analytic_reference']);summary={'evidence':'E1 independent measurement fixture; not camera tracking or calibrated probability','tracking':results,'risk_static_analytic_case':r,'notes':'NEES descriptive only; temporal samples correlated; no statistical consistency claim'};(out/'summary.json').write_text(json.dumps(summary,indent=2));print(json.dumps(summary,indent=2))
if __name__=='__main__':main()
