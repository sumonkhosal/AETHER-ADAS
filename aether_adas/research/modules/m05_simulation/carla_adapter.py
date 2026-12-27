"""CARLA 0.9.16 optional recorder. UNTESTED on a real simulator.
Dedicated localhost simulator only; built-in traffic autopilot, never AETHER control.
Reference depth saved encoded and not scored until depth semantics independently checked.
"""
from collections import defaultdict,deque
from pathlib import Path
import hashlib, math, queue, time
import numpy as np
from .recording import Rig,Writer,Observation
from .map_import import require_carla
from ...core import SimulationContext,SimulationOnlyGate,carla_ue_pose_to_flu,carla_ue_rotation_to_flu,se3_from_rt

class FrameCollector:
    """Bounded frame-keyed collector; no arrival-order pairing, no stale-frame reuse."""
    def __init__(self,names=('left','right','reference_depth'),max_frames=16):
        self.names=tuple(names); self.max_frames=max_frames; self.items={}; self.retired=-1; self.dropped=0
    def add(self,frame,name,data):
        if name not in self.names or type(frame) is not int or frame<=self.retired:
            self.dropped+=1; return
        if frame not in self.items and len(self.items)>=self.max_frames:
            old=min(self.items); del self.items[old]; self.dropped+=1
        row=self.items.setdefault(frame,{})
        if name in row: self.dropped+=1; return
        row[name]=data
    def take(self,frame):
        if frame<=self.retired: raise ValueError('frame retired')
        item=self.items.pop(frame,{})
        self.retired=frame
        for k in list(self.items):
            if k<=frame: del self.items[k]; self.dropped+=1
        return item,all(name in item for name in self.names)

def decode_depth_bgra(raw):
    a=np.asarray(raw,dtype=np.uint8)
    if a.ndim!=3 or a.shape[-1]!=4: raise ValueError('BGRA image required')
    x=a.astype(np.uint32); return (1000.0*(x[:,:,2]+256*x[:,:,1]+65536*x[:,:,0])/(2**24-1)).astype(np.float32)

def _image_data(im,rig):
    a=np.frombuffer(im.raw_data,dtype=np.uint8)
    if a.size!=rig.width*rig.height*4: raise ValueError('CARLA image size mismatch')
    return a.reshape(rig.height,rig.width,4).copy()

def _location(carla,world_map,latlon):
    lat,lon=latlon; loc=world_map.geolocation_to_transform(carla.GeoLocation(latitude=lat,longitude=lon,altitude=0.))
    g=world_map.transform_to_geolocation(loc)
    if abs(g.latitude-lat)>1e-5 or abs(g.longitude-lon)>1e-5: raise ValueError('map georeference roundtrip failed')
    wp=world_map.get_waypoint(loc,project_to_road=True,lane_type=carla.LaneType.Driving)
    if wp is None or wp.transform.location.distance(loc)>100: raise ValueError('endpoint not within 100 m of drivable lane')
    return wp.transform.location

def route_waypoints(carla,world_map,start,goal):
    try: from agents.navigation.global_route_planner import GlobalRoutePlanner
    except ImportError as e: raise RuntimeError('CARLA PythonAPI/carla agents package required on PYTHONPATH') from e
    a=_location(carla,world_map,start); b=_location(carla,world_map,goal); path=GlobalRoutePlanner(world_map,2.).trace_route(a,b)
    locs=[wp.transform.location for wp,opt in path]
    if len(locs)<2 or locs[0].distance(a)>20 or locs[-1].distance(b)>20: raise ValueError('route endpoints not connected')
    lengths=[p.distance(q) for p,q in zip(locs,locs[1:])]
    if max(lengths)>30: raise ValueError('discontinuous route geometry')
    return path,locs,float(sum(lengths))

def capture(out,*,dedicated_server=False,port=2000,town='Town03',xodr=None,start=None,goal=None,frames=100,seed=42,weather='clear',autopilot=False,rig=Rig(),lag_ticks=6):
    if not dedicated_server: raise ValueError('explicit dedicated local simulator authorization required')
    if type(frames) is not int or not 1<=frames<=20000 or type(lag_ticks) is not int or not 2<=lag_ticks<=12: raise ValueError('invalid frame/lag budget')
    if (start is None)!=(goal is None) or (start is not None and not autopilot): raise ValueError('route requires both endpoints and CARLA built-in autopilot')
    if Path(out).exists(): raise FileExistsError(out)
    carla=require_carla(); c=carla.Client('127.0.0.1',port); c.set_timeout(45.)
    if c.get_client_version()!='0.9.16' or c.get_server_version()!='0.9.16': raise RuntimeError('expected matching CARLA 0.9.16')
    ctx=SimulationContext.create(run_id=f'carla-{seed}-{time.time_ns()}',simulator_backend='carla_0.9.16',seed=seed); SimulationOnlyGate.require_simulation(ctx)
    world=None; original=None; original_weather=None; tm=None; actors=[]; sensors=[]; writer=None
    inbox=queue.Queue(maxsize=3*(lag_ticks+10)); collector=FrameCollector(max_frames=lag_ticks+10); pending=deque(); callback_overflows=0
    try:
        if xodr:
            p=Path(xodr); text=p.read_text(encoding='utf-8'); world=c.generate_opendrive_world(text,carla.OpendriveGenerationParameters(vertex_distance=2.,max_road_length=500.,wall_height=0.,additional_width=.6,smooth_junctions=True,enable_mesh_visibility=True))
        else: world=c.load_world(town)
        original=world.get_settings(); original_weather=world.get_weather(); settings=world.get_settings(); settings.synchronous_mode=True; settings.fixed_delta_seconds=.1; settings.substepping=True; settings.max_substep_delta_time=.01; settings.max_substeps=12; settings.no_rendering_mode=False; world.apply_settings(settings)
        world.set_pedestrians_seed(seed)
        weathers={'clear':carla.WeatherParameters.ClearNoon,'rain':carla.WeatherParameters.HardRainNoon,'fog':carla.WeatherParameters(cloudiness=75.,fog_density=80.,fog_distance=10.),'night':carla.WeatherParameters(sun_altitude_angle=-30.)}
        if weather not in weathers: raise ValueError('unsupported weather')
        world.set_weather(weathers[weather]); world_map=world.get_map(); route=None; route_length=None
        if start is not None:
            route,locs,route_length=route_waypoints(carla,world_map,start,goal); spawn=route[0][0].transform; spawn.location.z+=.5
        else:
            points=world_map.get_spawn_points()
            if not points: raise RuntimeError('no spawn points')
            spawn=points[seed%len(points)]
        ego=world.try_spawn_actor(world.get_blueprint_library().find('vehicle.tesla.model3'),spawn)
        if ego is None: raise RuntimeError('ego spawn failed')
        actors.append(ego)
        # Actor origin != canonical rear axle ground reference in general. Use explicit virtual rig
        # anchored at actor origin, disable route BEV accuracy claims until rig origin verified.
        for name,blueprint,side in [('left','sensor.camera.rgb','left'),('right','sensor.camera.rgb','right'),('reference_depth','sensor.camera.depth','left')]:
            bp=world.get_blueprint_library().find(blueprint)
            for k,v in {'image_size_x':str(rig.width),'image_size_y':str(rig.height),'fov':str(math.degrees(2*math.atan(rig.width/(2*rig.focal_px)))),'sensor_tick':'0.0'}.items(): bp.set_attribute(k,v)
            # CARLA lens distortion settings must be confirmed by checkerboard/known projection.
            if bp.has_attribute('lens_k'): bp.set_attribute('lens_k','0.0')
            if bp.has_attribute('lens_kcube'): bp.set_attribute('lens_kcube','0.0')
            t=rig.T_base_cam(side)[:3,3]; tr=carla.Transform(carla.Location(x=float(t[0]),y=float(-t[1]),z=float(t[2])))
            s=world.spawn_actor(bp,tr,attach_to=ego,attachment_type=carla.AttachmentType.Rigid); actors.append(s); sensors.append(s)
            def callback(im,n=name):
                nonlocal callback_overflows
                try: inbox.put_nowait((int(im.frame),n,im))
                except queue.Full: callback_overflows+=1
            s.listen(callback)
        if autopilot:
            tm=c.get_trafficmanager(port+6000); tm.set_synchronous_mode(True); tm.set_random_device_seed(seed)
            if xodr: tm.set_osm_mode(True)
            ego.set_autopilot(True,tm.get_port())
            if route is not None: tm.set_path(ego,locs)
        writer=Writer(out,rig,'carla_recorded',ctx.run_id,{'carla_version':'0.9.16','map':world_map.name,'map_sha256':hashlib.sha256(world_map.to_opendrive().encode()).hexdigest(),'weather':weather,'seed':seed,'dt_ns':100000000,'driver':'CARLA Traffic Manager' if autopilot else 'stationary/uncontrolled ego','route_length_m':route_length,'start_latlon':start,'goal_latlon':goal,'depth_semantics':'encoded_reference_only_unverified','rig_status':'nominal_actor_origin_unverified','scope':'observation_only_no_driving_success_claim','lag_ticks':lag_ticks})
        def drain(wait=0.):
            deadline=time.monotonic()+wait
            while True:
                try: f,n,im=inbox.get(timeout=max(0.,deadline-time.monotonic()))
                except queue.Empty: break
                collector.add(f,n,im)
                if time.monotonic()>deadline and inbox.empty(): break
        def retire():
            f,stamp,truth=pending.popleft(); items,complete=collector.take(f); ob=None
            if 'reference_depth' in items: truth['reference_depth_bgra']=_image_data(items['reference_depth'],rig)
            if 'left' in items and 'right' in items:
                # Match both cameras to the snapshot acquisition timestamp.
                native=float(truth['native_sim_time_s'])
                if all(abs(items[n].timestamp-native)<1e-5 for n in ('left','right')):
                    ob=Observation(f,stamp,_image_data(items['left'],rig)[:,:,:3].copy(),_image_data(items['right'],rig)[:,:,:3].copy())
            writer.append(f,stamp,ob,truth,reason=None if ob else 'missing_or_mismatched_stereo')
        for i in range(frames+lag_ticks):
            f=int(world.tick()); snap=world.get_snapshot()
            if snap.frame!=f: raise RuntimeError('multiple tick owners or snapshot mismatch')
            if i<frames:
                actor=snap.find(ego.id)
                if actor is None: raise RuntimeError('ego actor disappeared')
                tr=actor.get_transform(); loc=tr.location
                # Use native rotation matrix rather than independent Euler convention.
                mat=np.asarray(tr.get_matrix(),float); R=carla_ue_rotation_to_flu(mat[:3,:3],tol=1e-6)
                # Remove only floating-point roundoff after the F00 rotation check.
                U,_,Vt=np.linalg.svd(R); R=U@Vt
                if np.linalg.det(R)<=0: raise ValueError('improper simulator rotation')
                T=se3_from_rt(R,np.array([loc.x,-loc.y,loc.z],float),tol=1e-9)
                pending.append((f,i*100000000,{'T_world_base':T,'native_sim_time_s':np.array(snap.timestamp.elapsed_seconds)}))
            drain(.02)
            if len(pending)>lag_ticks or (i>=frames and pending): retire()
        drain(.25)
        while pending: retire()
        writer.meta['metadata'].update(callback_overflows=callback_overflows,collector_dropped=collector.dropped,route_completed=False,route_completion_note='capture budget only; no route completion metric implemented'); writer.finish(); return writer.path
    finally:
        for s in reversed(sensors):
            try:s.stop()
            except Exception:pass
        for a in reversed(actors):
            try:a.destroy()
            except Exception:pass
        if tm is not None:
            try:tm.set_synchronous_mode(False)
            except Exception:pass
        try:
            if world is not None and original is not None: world.apply_settings(original)
            if world is not None and original_weather is not None: world.set_weather(original_weather)
        finally:ctx.revoke()
