"""Independent low-speed 2D world + noisy sensor emulator. No CARLA claim.
The control layer never receives truth directly. Evaluation only reads true state.
"""
import argparse,json,math
from pathlib import Path
import numpy as np
from aether_adas.research.core.safety import SimulationContext
from aether_adas.research.modules.situation.ego import PlanarEgoFilter,wrap
from aether_adas.research.modules.navigation import RouteFollower,NavObservation

def run(case,seed,cfg):
    rng=np.random.default_rng(seed);dt=cfg['dt_s'];n=cfg['max_steps'];p=np.linspace(0,40,161);route=np.c_[p, 2.5*np.sin(p/10) if case in ('curve','temporary_obstacle') else np.zeros_like(p)];yaw=math.atan2(*(route[1]-route[0])[::-1]);state=np.r_[route[0]+rng.normal(0,.1,2),yaw,0.,0.];ctx=SimulationContext.create(run_id=f'{case}_{seed}',simulator_backend='kinematic_fixture',seed=seed);f=RouteFollower(ctx,route);ekf=PlanarEgoFilter();rows=[];collisions=0;max_err=0.;finished=False;unknown=0;stop_count=0;R=np.diag([cfg['pose_std_m']**2]*2+[cfg['yaw_std_rad']**2]);obs_pos=route[78];prev=np.copy(state)
    try:
        for i in range(n):
            t=int(round(i*dt*1e9));active=case=='temporary_obstacle' and i<125;rel=obs_pos-state[:2];forward=np.array([np.cos(state[2]),np.sin(state[2])]);side=np.array([-forward[1],forward[0]]);clear=float(max(0.,rel@forward)) if active and rel@forward>=0 and abs(rel@side)<2. else 50.
            # Sensor emulator adds noise; dropout suppresses the pose, not ground truth evaluator.
            z=state[:3]+rng.normal(0,[cfg['pose_std_m'],cfg['pose_std_m'],cfg['yaw_std_rad']]);missing=case=='pose_dropout' and 60<=i<75
            e=ekf.step(t,pose=None if missing else z,pose_cov=R,speed=state[3]+rng.normal(0,cfg['speed_std_mps']),speed_var=cfg['speed_std_mps']**2,gyro=state[4]+rng.normal(0,cfg['gyro_std_radps']),gyro_var=cfg['gyro_std_radps']**2)
            x=e['state'];o=NavObservation(t,tuple(x[:2]),float(x[2]),max(0.,float(x[3])),max(0.,clear+rng.normal(0,cfg['clearance_std_m'])),valid=bool(e['valid']));cmd=f.step(o)
            unknown+=cmd.reason=='UNKNOWN_OBSERVATION';stop_count+=cmd.reason=='OBSTACLE_LIMIT' and cmd.target_speed_mps<.2
            # Independent plant integration, deliberately separate from estimator.
            v=max(0.,state[3]+cmd.acceleration_mps2*dt);w=v/2.7*np.tan(cmd.steering_rad);state[:2]+=dt*v*np.array([np.cos(state[2]+.5*w*dt),np.sin(state[2]+.5*w*dt)]);state[2]=wrap(state[2]+w*dt);state[3:]=[v,w]
            err=float(np.min(np.linalg.norm(route-state[:2],axis=1)));max_err=max(max_err,err);hit=active and np.linalg.norm(state[:2]-obs_pos)<cfg['collision_radius_m'];collisions+=bool(hit)
            rows.append({'t_s':i*dt,'truth':state.tolist(),'estimate':x.tolist(),'cross_track_m':err,'reason':cmd.reason,'collision':bool(hit)})
            if np.linalg.norm(route[-1]-state[:2])<=cfg['goal_radius_m'] and v<=cfg['max_goal_speed_mps']:finished=True;break
            if hit:break
    finally:ctx.revoke()
    return {'case':case,'seed':seed,'finished':finished,'collision_frames':collisions,'max_cross_track_m':max_err,'duration_s':len(rows)*dt,'unknown_stop_ticks':unknown,'obstacle_stop_ticks':stop_count,'goal_error_m':float(np.linalg.norm(route[-1]-state[:2])),'passed':bool(finished and collisions==0 and max_err<=cfg['max_cross_track_m']),'rows':rows,'route':route.tolist()}

def main():
    p=argparse.ArgumentParser();p.add_argument('--out',required=True);p.add_argument('--config',default='configs/research/navigation_fixture_gate.json');a=p.parse_args();cfg=json.loads(Path(a.config).read_text());out=Path(a.out);out.mkdir(parents=True,exist_ok=False);results=[]
    for case in cfg['cases']:
        for seed in cfg['seeds']:
            r=run(case,seed,cfg);(out/f'{case}_{seed}.json').write_text(json.dumps(r,allow_nan=False));r={k:v for k,v in r.items() if k not in ('rows','route')};results.append(r);print(json.dumps(r),flush=True)
    (out/'summary.json').write_text(json.dumps({'evidence':cfg['evidence'],'config':cfg,'passed':sum(x['passed'] for x in results),'total':len(results),'success_fraction':sum(x['passed'] for x in results)/len(results),'results':results},indent=2))
if __name__=='__main__':main()
