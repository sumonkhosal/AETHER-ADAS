"""Closed-loop *analytic fixture* driven by image-derived poses, not CARLA.
Scene renderer and evaluator access plant truth; the policy receives only the
hybrid estimate, a noisy wheel-speed observation, and a synthetic range sensor.
The known route is expressed relative to the declared initial fixture origin.
"""
import argparse,json,math
from pathlib import Path
import cv2,numpy as np
from aether_adas.research.core import se3_from_rt,se3_inv,se3_log
from aether_adas.research.core.safety import SimulationContext
from aether_adas.research.modules.m01_multicam_slam.synthetic import Scene
from aether_adas.research.modules.m01_multicam_slam.engine import Rig,CAMERAS
from aether_adas.research.modules.hybrid import HybridPipeline
from aether_adas.research.modules.navigation import RouteFollower,NavObservation
from scripts.hybrid_run import factory

def run(c,profile,model_cfg,approved):
    rng=np.random.default_rng(c['seed']);cv2.setNumThreads(1);cv2.setRNGSeed(123);rig=Rig();scene=Scene(rig,c['seed']);p=HybridPipeline(rig,run_id='visual_closed_loop',**factory(model_cfg,profile=profile,approved=approved));route=np.c_[np.linspace(0,c['route_length_m'],101),np.zeros(101)];x=np.zeros(4);dt=c['dt_s'];rows=[];ctx=SimulationContext.create(run_id='visual_closed_loop',simulator_backend='analytic_raytraced_fixture',seed=c['seed']);controller=RouteFollower(ctx,route,max_speed_mps=c['max_speed_mps']);completed=False;collision=False
    def pose():
        a=x[2];return se3_from_rt(np.array([[np.cos(a),-np.sin(a),0],[np.sin(a),np.cos(a),0],[0,0,1.]]),np.r_[x[:2],0.])
    def clearance():
        # Independent planar sector-range fixture: nearest static box/wall along
        # center and offset rays, conservative over three rays. Not inferred GT actor API.
        values=[];direction=np.array([np.cos(x[2]),np.sin(x[2])]);side=np.array([-direction[1],direction[0]])
        for offset in (-.6,0,.6):
            o=x[:2]+offset*side;v=direction
            for ax,lim in [(0,-12.),(0,12.),(1,-7.),(1,7.)]:
                if abs(v[ax])>1e-8:
                    r=(lim-o[ax])/v[ax]
                    if r>=0:values.append(r)
            for lo,hi in scene.boxes:
                start,end=0.,50.
                for k in range(2):
                    if abs(v[k])<1e-8:
                        if not lo[k]<=o[k]<=hi[k]:start,end=1.,0.
                    else:
                        a,b=sorted([(lo[k]-o[k])/v[k],(hi[k]-o[k])/v[k]]);start=max(start,a);end=min(end,b)
                if start<=end:values.append(start)
        return max(0.,min(values,default=50.)+rng.normal(0,c['clearance_std_m']))
    try:
        for i in range(c['max_steps']):
            T=pose();images={n:scene.image(T,n) for n in CAMERAS};stamp=int(round(i*dt*1e9));r,_=p.step(i,stamp,images);E=None if r['pose'] is None else np.asarray(r['pose']);valid=E is not None and r['slam_state']!='LOST';speed=max(0.,x[3]+rng.normal(0,c['wheel_speed_std_mps']));ob=NavObservation(stamp,(0.,0.) if not valid else tuple(E[:2,3]),0. if not valid else float(np.arctan2(E[1,0],E[0,0])),speed,clearance(),valid=bool(valid));cmd=controller.step(ob)
            # Independently score the current pose before the plant moves.
            ep=None if E is None else float(np.linalg.norm(E[:3,3]-T[:3,3]));ea=None if E is None else float(np.linalg.norm(se3_log(se3_inv(T)@E)[3:])*180/np.pi);good=ep is not None and ep<=c['max_pose_translation_m'] and ea<=c['max_pose_rotation_deg'];ct=float(np.min(np.linalg.norm(route-x[:2],axis=1)));rows.append({'seq':i,'t_s':i*dt,'truth':x.tolist(),'pose':r['pose'],'translation_error_m':ep,'rotation_error_deg':ea,'pose_success':bool(good),'cross_track_m':ct,'command':vars(cmd),'slam_state':r['slam_state'],'neural_calls':sum(v.get('detector')=='OK' for v in r['detection_status'].values()),'depth_calls':len(r['relative_depth_envelopes'])})
            if np.linalg.norm(route[-1]-x[:2])<=c['goal_radius_m'] and x[3]<=c['goal_speed_mps'] and i>0:completed=True;break
            v=max(0.,x[3]+cmd.acceleration_mps2*dt);w=v/2.7*np.tan(cmd.steering_rad);x[:2]+=v*dt*np.array([np.cos(x[2]+.5*w*dt),np.sin(x[2]+.5*w*dt)]);x[2]+=w*dt;x[3]=v
            # Evaluate contact of a toy circular vehicle with independently specified boxes.
            for lo,hi in scene.boxes:
                if np.linalg.norm(x[:2]-np.clip(x[:2],lo[:2],hi[:2]))<.9:collision=True
            if collision:break
    finally:ctx.revoke()
    rate=sum(r['pose_success'] for r in rows)/len(rows);ct=max(r['cross_track_m'] for r in rows);return {'evidence':c['evidence'],'profile':profile,'route':route.tolist(),'frames':len(rows),'completed':completed,'collision':collision,'pose_success_fraction':rate,'maximum_cross_track_m':ct,'goal_error_m':float(np.linalg.norm(route[-1]-x[:2])),'neural_detector_calls':sum(r['neural_calls'] for r in rows),'neural_depth_calls':sum(r['depth_calls'] for r in rows),'passed':bool(completed and not collision and ct<=c['maximum_cross_track_m'] and rate>=c['minimum_pose_success_fraction']),'rows':rows,'config':c}

def main():
    p=argparse.ArgumentParser();p.add_argument('--out',required=True);p.add_argument('--profile',choices=['classical','hybrid'],default='classical');p.add_argument('--approve-local-models',action='store_true');p.add_argument('--config',default='configs/research/visual_navigation_fixture_gate.json');a=p.parse_args();c=json.loads(Path(a.config).read_text());m=json.loads(Path('configs/research/hybrid_background_profile.json').read_text());r=run(c,a.profile,m,a.approve_local_models);out=Path(a.out);out.mkdir(parents=True,exist_ok=False);(out/'result.json').write_text(json.dumps(r,indent=2,allow_nan=False));print(json.dumps({k:v for k,v in r.items() if k not in ('rows','route')},indent=2))
if __name__=='__main__':main()
