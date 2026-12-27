"""EXPERIMENTAL CARLA 0.9.16 low-speed route-following pilot (simulation only).

This path is isolated from normal observation-only CARLA recording. It is not a
traffic-aware planner, a camera-only control benchmark, a certified safety system,
or a validated control backend. Uses idealized simulated bumper ray range and
simulated speed measurements. Tested policy mapping only; live server needed.
"""
from collections import deque
from dataclasses import dataclass
import math, queue, time, hashlib
from pathlib import Path
import numpy as np
import cv2
from ...core import se3_inv,se3_log,R_BASE_CAM_IDEAL,SimulationContext,SimulationOnlyGate
from ...core.geometry import validate_se3
from ..m01_multicam_slam.engine import Rig,CAMERAS
from ..m01_multicam_slam.carla_runner import Writer,pose
from ..m05_simulation.carla_adapter import FrameCollector
from ..m05_simulation.map_import import require_carla
from ..m05_simulation.recording import write_json
from .core import RouteFollower,NavObservation,NavCommand

FRAME='carla_initial_actor_flu'
MAX_AGE_TICKS=2
DT_NS=100_000_000
MAX_SPEED=1.0
PILOT_GATE={'minimum_pose_success_fraction':.9,'max_position_error_m':1.,'max_rotation_error_deg':3.,'max_cross_track_m':.5,'max_goal_error_m':.75,'max_final_speed_mps':.15,'minimum_route_m':10.,'no_collisions':True,'no_lane_invasions':True,'max_speed_mps':1.0,'max_sensor_age_ticks':MAX_AGE_TICKS,'note':'Proposed pilot gate; isolated low-speed route only, idealized range and speed. Not the 20-case CARLA acceptance matrix.'}

@dataclass(frozen=True)
class ControlDecision:
    steer_carla_rad:float
    target_speed_mps:float
    acceleration_mps2:float
    brake:bool
    reason:str

class PilotPolicy:
    """Consumes only same-frame pose, idealized speed and range observations.
    No CARLA actor handle or ground-truth trajectory is accepted by the policy.
    """
    def __init__(self,ctx,route,*,wheelbase_m=2.875):
        SimulationOnlyGate.require_simulation(ctx);self.ctx=ctx;self.follower=RouteFollower(ctx,route,wheelbase_m=wheelbase_m,frame=FRAME,max_speed_mps=MAX_SPEED);self.last_frame=None
    def decide(self,summary,*,acquired_frame,current_frame,speed_mps,clearance_m):
        SimulationOnlyGate.require_simulation(self.ctx)
        stop=lambda reason:ControlDecision(0.,0.,-3.,True,reason)
        if type(acquired_frame)!=int or type(current_frame)!=int or acquired_frame<0 or not 0<=current_frame-acquired_frame<=MAX_AGE_TICKS:return stop('STALE_CAMERA_BUNDLE')
        if self.last_frame is not None and acquired_frame<=self.last_frame:return stop('DUPLICATE_CAMERA_BUNDLE')
        self.last_frame=acquired_frame
        if not isinstance(summary,dict) or summary.get('seq')!=acquired_frame:return stop('FRAME_ID_MISMATCH')
        try:
            stamp=int(summary['stamp_ns']);E=np.asarray(summary['pose'],float) if summary.get('pose') is not None else None
            valid=E is not None and E.shape==(4,4) and np.isfinite(E).all() and summary['slam_state'] in ('TRACKING','RELOCALIZED','OK') and summary['slam_diagnostics'].get('views_used',0)>=2 and set(summary.get('cameras',[]))==set(CAMERAS)
            if valid:validate_se3(E)
            if not np.isfinite(speed_mps) or not 0<=speed_mps<=MAX_SPEED+.4:return stop('INVALID_OR_EXCESS_SPEED')
            if clearance_m is None or not np.isfinite(clearance_m) or clearance_m<0:return stop('UNKNOWN_CLEARANCE')
            ob=NavObservation(stamp,tuple(E[:2,3]) if valid else (0.,0.),float(np.arctan2(E[1,0],E[0,0])) if valid else 0.,float(speed_mps),float(clearance_m),valid=bool(valid),frame=FRAME)
            cmd=self.follower.step(ob)
        except (ValueError,TypeError,KeyError,OverflowError):return stop('INVALID_OBSERVATION')
        if not valid or cmd.target_speed_mps<=.05:return stop(cmd.reason)
        # CARLA 0.9.16 VehicleAckermannControl.steer: positive to right (UE).
        # F00 FLU positive yaw/steering is left. Unit is radians, not normalized steer.
        return ControlDecision(float(np.clip(-cmd.steering_rad,-.30,.30)),float(np.clip(cmd.target_speed_mps,0.,MAX_SPEED)),float(np.clip(cmd.acceleration_mps2,-2.,1.)),False,cmd.reason)

def apply_sim_command(carla,ego,ctx,d):
    SimulationOnlyGate.require_simulation(ctx)
    if ctx.simulator_backend!='carla_0.9.16_navigation_pilot':raise PermissionError('CARLA pilot context required')
    if not isinstance(d,ControlDecision) or not np.isfinite([d.steer_carla_rad,d.target_speed_mps,d.acceleration_mps2]).all() or abs(d.steer_carla_rad)>.30 or not 0<=d.target_speed_mps<=MAX_SPEED or not -3.<=d.acceleration_mps2<=1.:
        ego.apply_control(carla.VehicleControl(brake=1.,throttle=0.,steer=0.));raise ValueError('invalid simulation-only command')
    if d.brake or d.target_speed_mps<=.05:ego.apply_control(carla.VehicleControl(brake=1.,throttle=0.,steer=0.))
    else:ego.apply_ackermann_control(carla.VehicleAckermannControl(steer=d.steer_carla_rad,steer_speed=.3,speed=d.target_speed_mps,acceleration=d.acceleration_mps2,jerk=0.))

def select_route(carla,world_map,seed,length_m=12.):
    """Known map prior, no intersection crossing or arbitrary branching."""
    spawns=world_map.get_spawn_points()
    if not spawns:raise RuntimeError('no spawn points')
    for i in range(len(spawns)):
        spawn=spawns[(seed+i)%len(spawns)];wp=world_map.get_waypoint(spawn.location,project_to_road=True,lane_type=carla.LaneType.Driving)
        if wp is None or wp.is_junction or wp.lane_width<2.8:continue
        waypoints=[wp];ok=True
        for _ in range(math.ceil(length_m/.5)):
            nxt=waypoints[-1].next(.5)
            if len(nxt)!=1 or nxt[0].is_junction or nxt[0].road_id!=wp.road_id or nxt[0].lane_id!=wp.lane_id or nxt[0].lane_width<2.8:ok=False;break
            angle=(nxt[0].transform.rotation.yaw-wp.transform.rotation.yaw+180)%360-180
            if abs(angle)>20 or abs(nxt[0].transform.location.z-wp.transform.location.z)>.4:ok=False;break
            waypoints.append(nxt[0])
        if ok:return spawn,waypoints
    raise RuntimeError('no suitable isolated non-junction pilot segment found')

def ideal_range(carla,world,ego,tr):
    """Privileged simulator geometry sensor, not camera-derived obstacle clearance.
    No hits means no intersected geometry on these finite rays, not free space in general.
    """
    bb=ego.bounding_box;distances=[]
    for lateral in (-.8,0.,.8):
        for vertical in (-.3,.3):
            x=float(bb.location.x+bb.extent.x+.1);y=float(bb.location.y+lateral*bb.extent.y);z=float(bb.location.z+vertical*bb.extent.z)
            a=tr.transform(carla.Location(x=x,y=y,z=z));b=tr.transform(carla.Location(x=x+15.,y=y,z=z));hits=world.cast_ray(a,b)
            distances.append(min([float(a.distance(h.location)) for h in hits]+[15.]))
    return min(distances) if distances and np.isfinite(distances).all() else None

def run_pilot(out,*,town='Town03',seed=21,frames=400,port=2000,rig=Rig(),dedicated=False,approved=False,observer=None,checkpoint=None):
    """Live-only, dedicated empty town, no Traffic Manager or autopilot for ego.
    The independent scorer reads truth after observations. Source is unverified until
    tested with the actual CARLA 0.9.16 server and camera timing/calibration.
    """
    if not dedicated or not approved or not callable(observer):raise PermissionError('explicit dedicated simulator and experimental pilot approval required')
    if town not in ('Town01','Town02','Town03','Town04','Town05','Town07','Town10HD') or type(frames)!=int or not 300<=frames<=1200:raise ValueError('pilot requires standard town and 300–1200 ticks')
    if Path(out).exists():raise FileExistsError(out)
    carla=require_carla();client=carla.Client('127.0.0.1',port);client.set_timeout(45.)
    if client.get_client_version()!='0.9.16' or client.get_server_version()!='0.9.16':raise RuntimeError('requires matching CARLA 0.9.16')
    ctx=SimulationContext.create(run_id=f'carla-pilot-{seed}-{time.time_ns()}',simulator_backend='carla_0.9.16_navigation_pilot',seed=seed);world=None;old=None;old_weather=None;ego=None;actors=[];sensors=[];inbox=queue.Queue(maxsize=128);collector=FrameCollector(CAMERAS,max_frames=16);pending=deque();collisions=[];invasions=[];mount_errors=[];overflows=0;rows=[];control_rows=[];applied_rows=[];writer=None;route=None
    stop=ControlDecision(0.,0.,-3.,True,'INITIAL_BRAKE');cmd=stop;goal_count=0;completed=False
    def check():
        if checkpoint is not None:checkpoint()
    try:
        world=client.load_world(town);old=world.get_settings();old_weather=world.get_weather();st=world.get_settings();st.synchronous_mode=True;st.fixed_delta_seconds=.1;st.substepping=True;st.max_substep_delta_time=.01;st.max_substeps=12;st.no_rendering_mode=False;world.apply_settings(st);world.set_weather(carla.WeatherParameters.ClearNoon);m=world.get_map()
        spawn,wps=select_route(carla,m,seed);lib=world.get_blueprint_library();ego=world.try_spawn_actor(lib.find('vehicle.tesla.model3'),spawn)
        if ego is None:raise RuntimeError('ego spawn failed')
        actors.append(ego);ego.set_autopilot(False);apply_sim_command(carla,ego,ctx,stop)
        # Settle stationary, then declare a single known initial pose prior. No ongoing
        # true position is given to the controller; only simulated speed/ray-range.
        for _ in range(10):check();world.tick()
        initial=ego.get_transform();anchor=pose(initial);inv=se3_inv(anchor);route=np.asarray([(inv@np.array([w.transform.location.x,-w.transform.location.y,w.transform.location.z,1.]))[:2] for w in wps]);route[0]=[0.,0.]
        if np.any(np.linalg.norm(np.diff(route,axis=0),axis=1)<.01):raise RuntimeError('degenerate pilot route')
        policy=PilotPolicy(ctx,route)
        for n in CAMERAS:
            bp=lib.find('sensor.camera.rgb');E=rig.extrinsic(n)
            for k,v in {'image_size_x':str(rig.width),'image_size_y':str(rig.height),'fov':str(math.degrees(2*math.atan(rig.width/(2*rig.focal_px)))),'sensor_tick':'0.0','lens_k':'0.0','lens_kcube':'0.0'}.items():
                if bp.has_attribute(k):bp.set_attribute(k,v)
            tr=carla.Transform(carla.Location(x=float(E[0,3]),y=float(-E[1,3]),z=float(E[2,3])),carla.Rotation(yaw=180. if n.startswith('rear') else 0.));a=world.spawn_actor(bp,tr,attach_to=ego,attachment_type=carla.AttachmentType.Rigid);actors.append(a);sensors.append(a)
            def cb(im,name=n):
                nonlocal overflows
                try:inbox.put_nowait((int(im.frame),name,im))
                except queue.Full:overflows+=1
            a.listen(cb)
        for blueprint,events in [('sensor.other.collision',collisions),('sensor.other.lane_invasion',invasions)]:
            sensor=world.spawn_actor(lib.find(blueprint),carla.Transform(),attach_to=ego);actors.append(sensor);sensors.append(sensor);sensor.listen(lambda ev,lst=events:lst.append(int(ev.frame)))
        writer=Writer(out,rig,'carla_recorded',{'version':'0.9.16','map':m.name,'map_sha256':hashlib.sha256(m.to_opendrive().encode()).hexdigest(),'seed':seed,'weather':'clear','driver':'AETHER experimental low-speed pilot','initial_pose_prior':anchor.tolist(),'route_frame':FRAME,'route_xy_m':route.tolist(),'range_source':'idealized simulator cast_ray','speed_source':'idealized simulator velocity magnitude','dt_ns':DT_NS,'requested_frames':frames,'frame_origin':'actor origin; not verified rear axle','control_gate':PILOT_GATE})
        def drain(wait=.035):
            deadline=time.monotonic()+wait
            while True:
                try:f,n,im=inbox.get(timeout=max(0.,deadline-time.monotonic()))
                except queue.Empty:break
                collector.add(f,n,im)
                if time.monotonic()>=deadline and inbox.empty():break
        def retire(current,control=True):
            nonlocal cmd,goal_count,completed
            f,stamp,native,T,speed,clearance=pending.popleft();row,_=collector.take(f);images={}
            for n,im in row.items():
                if abs(im.timestamp-native)>1e-5:continue
                raw=np.frombuffer(im.raw_data,np.uint8)
                if raw.size!=rig.width*rig.height*4:continue
                E=se3_inv(T)@pose(im.transform);E[:3,:3]=E[:3,:3]@R_BASE_CAM_IDEAL;err=float(np.linalg.norm(se3_log(se3_inv(rig.extrinsic(n))@E)));mount_errors.append(err)
                if err<=1e-3:images[n]=raw.reshape(rig.height,rig.width,4)[:,:,:3].copy()
            writer.add(f,stamp,images,T);summary=observer(f,stamp,images);rows.append(summary)
            if control:
                cmd=policy.decide(summary,acquired_frame=f,current_frame=current,speed_mps=speed,clearance_m=clearance)
                if collisions or invasions:cmd=ControlDecision(0.,0.,-3.,True,'CONTACT_OR_LANE_INVASION')
                if cmd.reason=='GOAL_STOP' and speed<.15:goal_count+=1
                else:goal_count=0
                completed=goal_count>=3
            control_rows.append({'seq':f,'sensor_age_ticks':current-f,'ideal_speed_mps':speed,'ideal_clearance_m':clearance,'command':vars(cmd) if control else None,'eligible_next_tick':bool(control and not completed and not collisions and not invasions)})
        for i in range(frames):
            check()
            if collisions or invasions:break
            apply_sim_command(carla,ego,ctx,cmd);f=int(world.tick());applied_rows.append({'seq':f,'command':vars(cmd)});s=world.get_snapshot()
            if int(s.frame)!=f:raise RuntimeError('unexpected tick owner')
            a=s.find(ego.id)
            if a is None:raise RuntimeError('ego disappeared')
            tr=a.get_transform();vel=a.get_velocity();speed=float(math.sqrt(vel.x**2+vel.y**2+vel.z**2));clearance=ideal_range(carla,world,ego,tr);pending.append((f,i*DT_NS,float(s.timestamp.elapsed_seconds),pose(tr),speed,clearance));drain()
            if len(pending)>MAX_AGE_TICKS:retire(f)
            if completed or collisions or invasions:break
        # Stop ego and finish delayed camera delivery without issuing further motion commands.
        for _ in range(MAX_AGE_TICKS):
            apply_sim_command(carla,ego,ctx,stop);f=int(world.tick());applied_rows.append({'seq':f,'command':vars(stop)});drain(.08)
            if pending:retire(f,control=False)
        drain(.25)
        while pending:retire(f,control=False)
        final_actor=world.get_snapshot().find(ego.id)
        if final_actor is None:raise RuntimeError('ego disappeared at final stop')
        final_T=inv@pose(final_actor.get_transform());final_v=final_actor.get_velocity();final_speed=float(math.sqrt(final_v.x**2+final_v.y**2+final_v.z**2))
        writer.meta['metadata'].update(callback_overflows=overflows,collector_dropped=collector.dropped,mount_error_max=max(mount_errors,default=None),terminated_on_estimated_goal=completed,collisions=len(collisions),lane_invasions=len(invasions));writer.close()
        write_json(Path(out)/'control_log.json',{'observations':control_rows,'applied_tick_commands':applied_rows});write_json(Path(out)/'collision_events.json',collisions);write_json(Path(out)/'lane_invasion_events.json',invasions)
        # Independent outcome evaluator (true trajectory remains outside policy).
        from ..m01_multicam_slam.carla_runner import Recording
        rec=Recording(out);truth=[inv@rec.truth(x['seq']) for x in rec.meta['frames']];p=np.asarray([T[:2,3] for T in truth]);goal_error=float(np.linalg.norm(final_T[:2,3]-route[-1]));cross=float(max(np.min(np.linalg.norm(route-q,axis=1)) for q in np.vstack([p,final_T[:2,3]])));route_m=float(np.linalg.norm(np.diff(route,axis=0),axis=1).sum());valid=0
        first=se3_inv(rec.truth(rec.meta['frames'][0]['seq']))
        for r,T in zip(rows,[first@rec.truth(x['seq']) for x in rec.meta['frames']]):
            if r.get('pose') is None:continue
            E=np.asarray(r['pose']);pe=float(np.linalg.norm(E[:3,3]-T[:3,3]));ae=float(np.linalg.norm(se3_log(se3_inv(T)@E)[3:])*180/np.pi);valid+=int(pe<=PILOT_GATE['max_position_error_m'] and ae<=PILOT_GATE['max_rotation_error_deg'])
        rate=valid/max(1,len(rows));mount_ok=bool(mount_errors and max(mount_errors)<=1e-3)
        result={'evidence':'CARLA_experimental_closed_loop_pilot','completed':completed,'collisions':len(collisions),'lane_invasions':len(invasions),'frames':len(rows),'pose_success_fraction':rate,'route_length_m':route_m,'goal_error_m':goal_error,'max_cross_track_m':cross,'final_speed_mps':final_speed,'mount_check_passed':mount_ok,'gate':PILOT_GATE,'passed':bool(completed and not collisions and not invasions and route_m>=10 and rate>=.9 and goal_error<=.75 and cross<=.5 and final_speed<=.15 and mount_ok),'scope':'low-speed isolated CARLA route following with privileged range/speed; not camera-only autonomy or traffic-aware driving'}
        write_json(Path(out)/'navigation_metrics.json',result);return result
    finally:
        if ego is not None:
            try:apply_sim_command(carla,ego,ctx,stop)
            except Exception:pass
        for s in reversed(sensors):
            try:s.stop()
            except Exception:pass
        for a in reversed(actors):
            try:a.destroy()
            except Exception:pass
        try:
            if world is not None and old is not None:world.apply_settings(old);world.set_weather(old_weather)
        finally:ctx.revoke()
