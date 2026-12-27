"""Four-camera CARLA 0.9.16 recorder and offline evaluator.
CARLA server execution not tested in this environment. No AETHER actuation.
"""
import argparse, json, math, queue, time, hashlib
from pathlib import Path
from collections import deque
import cv2
import numpy as np
from .engine import Rig, CAMERAS, MultiCameraSLAM
from ...core import se3_inv,se3_log,se3_from_rt,carla_ue_rotation_to_flu,SimulationContext,SimulationOnlyGate
from ..m05_simulation.carla_adapter import FrameCollector,route_waypoints
from ..m05_simulation.map_import import require_carla
from ..m05_simulation.recording import write_json

class Writer:
    def __init__(self,out,rig,source,metadata):
        self.out=Path(out);self.out.mkdir(parents=True,exist_ok=False)
        for d in ('observations','ground_truth'):(self.out/d).mkdir()
        self.rig=rig;self.meta={'schema':'aether.multicam.recording.v1','rig':vars(rig),'source':source,'metadata':metadata,'frames':[],'complete':False};self.flush()
    def flush(self):write_json(self.out/'manifest.json',self.meta)
    def add(self,seq,stamp_ns,images,truth):
        if type(seq)!=int or type(stamp_ns)!=int or stamp_ns<0 or set(images)-set(CAMERAS):raise ValueError('invalid observation')
        if self.meta['frames'] and (seq<=self.meta['frames'][-1]['seq'] or stamp_ns<=int(self.meta['frames'][-1]['stamp_ns'])):raise ValueError('out of order recording')
        for name,im in images.items():
            if im.dtype!=np.uint8 or im.shape!=(self.rig.height,self.rig.width,3):raise ValueError('invalid image')
            if not cv2.imwrite(str(self.out/'observations'/f'{seq:08d}_{name}.png'),im):raise IOError('image write failed')
        np.save(self.out/'ground_truth'/f'{seq:08d}.npy',truth,allow_pickle=False)
        self.meta['frames'].append({'seq':seq,'stamp_ns':str(stamp_ns),'cameras':sorted(images)});self.flush()
    def close(self):self.meta['complete']=True;self.flush()

class Recording:
    def __init__(self,root):
        self.root=Path(root);self.meta=json.loads((self.root/'manifest.json').read_text());self.rig=Rig(**self.meta['rig'])
        if self.meta['schema']!='aether.multicam.recording.v1' or self.meta['source'] not in ('carla_recorded','synthetic_analytic'):raise ValueError('unsupported recording')
    def observations(self):
        for f in self.meta['frames']:
            if set(f['cameras'])-set(CAMERAS):raise ValueError('unknown camera')
            images={n:cv2.imread(str(self.root/'observations'/f"{f['seq']:08d}_{n}.png"),cv2.IMREAD_COLOR) for n in f['cameras']}
            if any(im is None for im in images.values()):raise IOError('missing recorded image')
            yield f['seq'],int(f['stamp_ns']),images
    def truth(self,seq):return np.load(self.root/'ground_truth'/f'{seq:08d}.npy',allow_pickle=False)

def pose(tr):
    mat=np.asarray(tr.get_matrix(),float);R=carla_ue_rotation_to_flu(mat[:3,:3],tol=1e-6);u,s,v=np.linalg.svd(R);R=u@v
    return se3_from_rt(R,np.array([tr.location.x,-tr.location.y,tr.location.z]))

def capture(out,*,town='Town03',seed=42,frames=600,weather='clear',port=2000,rig=Rig(),traffic=0,xodr=None,start=None,goal=None,dedicated=False,live=False,observer=None,checkpoint=None,observation_filter=None):
    if any(v is not None and not callable(v) for v in (checkpoint,observation_filter)):raise TypeError("hooks must be callable")
    if observer is not None and (not callable(observer) or live):raise ValueError("choose one observation consumer")
    if not dedicated:raise ValueError('explicit dedicated local CARLA authorization required')
    if not 1<=frames<=20000 or not 0<=traffic<=40:raise ValueError('frame/traffic budget')
    if (start is None)!=(goal is None):raise ValueError('both route endpoints required')
    if Path(out).exists():raise FileExistsError(out)
    carla=require_carla();client=carla.Client('127.0.0.1',port);client.set_timeout(45)
    if client.get_client_version()!='0.9.16' or client.get_server_version()!='0.9.16':raise RuntimeError('requires matching CARLA 0.9.16')
    ctx=SimulationContext.create(run_id=f'multicam-{seed}-{time.time_ns()}',simulator_backend='carla_0.9.16',seed=seed);SimulationOnlyGate.require_simulation(ctx)
    live_slam=MultiCameraSLAM(rig,max_keyframes=500) if live else None
    if live:cv2.setNumThreads(1);cv2.setRNGSeed(123)
    world=None;old=None;old_weather=None;actors=[];sensors=[];tm=None;writer=None;inbox=queue.Queue(maxsize=128);collector=FrameCollector(CAMERAS,max_frames=24);pending=deque();overflows=0;calibration_errors=[]
    try:
        world=client.generate_opendrive_world(Path(xodr).read_text(encoding='utf-8'),carla.OpendriveGenerationParameters(vertex_distance=2.,max_road_length=500.)) if xodr else client.load_world(town)
        old=world.get_settings();old_weather=world.get_weather();st=world.get_settings();st.synchronous_mode=True;st.fixed_delta_seconds=.1;st.substepping=True;st.max_substep_delta_time=.01;st.max_substeps=12;st.no_rendering_mode=False;world.apply_settings(st)
        choices={'clear':carla.WeatherParameters.ClearNoon,'rain':carla.WeatherParameters.HardRainNoon,'night':carla.WeatherParameters(sun_altitude_angle=-30.),'fog':carla.WeatherParameters(cloudiness=75.,fog_density=80.,fog_distance=10.)}
        # Some CARLA versions lack ClearNight; use explicit parameters below instead.
        world.set_weather(choices[weather]);m=world.get_map();route=None;locs=None
        if start is not None:route,locs,length=route_waypoints(carla,m,start,goal);spawn=route[0][0].transform;spawn.location.z+=.5
        else:
            spawns=m.get_spawn_points();spawn=spawns[seed%len(spawns)]
        lib=world.get_blueprint_library();ego=world.try_spawn_actor(lib.find('vehicle.tesla.model3'),spawn)
        if ego is None:raise RuntimeError('ego spawn failed')
        actors.append(ego)
        for n in CAMERAS:
            bp=lib.find('sensor.camera.rgb');E=rig.extrinsic(n)
            for k,v in {'image_size_x':str(rig.width),'image_size_y':str(rig.height),'fov':str(math.degrees(2*math.atan(rig.width/(2*rig.focal_px)))),'sensor_tick':'0.0','lens_k':'0.0','lens_kcube':'0.0'}.items():
                if bp.has_attribute(k):bp.set_attribute(k,v)
            tr=carla.Transform(carla.Location(x=float(E[0,3]),y=float(-E[1,3]),z=float(E[2,3])),carla.Rotation(yaw=180. if n.startswith('rear') else 0.))
            a=world.spawn_actor(bp,tr,attach_to=ego,attachment_type=carla.AttachmentType.Rigid);actors.append(a);sensors.append(a)
            def cb(im,name=n):
                nonlocal overflows
                try:inbox.put_nowait((int(im.frame),name,im))
                except queue.Full:overflows+=1
            a.listen(cb)
        tm=client.get_trafficmanager(port+6000);tm.set_synchronous_mode(True);tm.set_random_device_seed(seed)
        if xodr:tm.set_osm_mode(True)
        ego.set_autopilot(True,tm.get_port())
        if locs is not None:tm.set_path(ego,locs)
        rng=np.random.default_rng(seed);spawns=m.get_spawn_points();vehicles=sorted(lib.filter('vehicle.*'),key=lambda b:b.id)
        for k in rng.permutation(len(spawns)):
            if len(actors)-5>=traffic:break
            a=world.try_spawn_actor(vehicles[int(rng.integers(len(vehicles)))],spawns[k])
            if a is not None:actors.append(a);a.set_autopilot(True,tm.get_port())
        writer=Writer(out,rig,'carla_recorded',{'version':'0.9.16','map':m.name,'map_sha256':hashlib.sha256(m.to_opendrive().encode()).hexdigest(),'seed':seed,'weather':weather,'driver':'CARLA Traffic Manager only','requested_traffic':traffic,'spawned_traffic':len(actors)-5,'start':start,'goal':goal,'frame_origin':'CARLA actor origin, NOT calibrated rear axle','calibration':'nominal rectified virtual rig; projection validation pending','dt_ns':100000000})
        def drain(wait=.03):
            deadline=time.monotonic()+wait
            while True:
                try:f,n,im=inbox.get(timeout=max(0.,deadline-time.monotonic()))
                except queue.Empty:break
                collector.add(f,n,im)
                if time.monotonic()>=deadline and inbox.empty():break
        def retire():
            f,stamp,native,T=pending.popleft();row,_=collector.take(f);images={}
            from ...core import R_BASE_CAM_IDEAL
            for n,im in row.items():
                if abs(im.timestamp-native)>1e-5:continue
                raw=np.frombuffer(im.raw_data,np.uint8)
                if raw.size!=rig.width*rig.height*4:continue
                # Evaluator-side mount consistency check, NOT fed to estimator.
                E=se3_inv(T)@pose(im.transform);E[:3,:3]=E[:3,:3]@R_BASE_CAM_IDEAL
                err=se3_log(se3_inv(rig.extrinsic(n))@E);calibration_errors.append(float(np.linalg.norm(err)))
                if np.linalg.norm(err)>1e-3:continue
                images[n]=raw.reshape(rig.height,rig.width,4)[:,:,:3].copy()
            if observation_filter is not None:images=observation_filter(len(writer.meta["frames"]),images)
            writer.add(f,stamp,images,T)
            if observer is not None:observer(f,stamp,images)
            if live_slam is not None:
                e=live_slam.step(f,stamp,images);r={'seq':f,'stamp_ns':str(stamp),'state':e.state,'pose':None if e.T_map_base is None else e.T_map_base.tolist(),**e.diagnostics}
                with (writer.out/'live_predictions.jsonl').open('a',encoding='utf-8') as fp:fp.write(json.dumps(r,allow_nan=False)+'\n')
        for i in range(frames+6):
            if checkpoint is not None:checkpoint()
            f=int(world.tick());s=world.get_snapshot()
            if s.frame!=f:raise RuntimeError('unexpected tick owner')
            if i<frames:
                a=s.find(ego.id)
                if a is None:raise RuntimeError('ego disappeared')
                pending.append((f,i*100000000,float(s.timestamp.elapsed_seconds),pose(a.get_transform())))
            drain()
            if len(pending)>6 or (i>=frames and pending):retire()
        drain(.25)
        while pending:
            if checkpoint is not None:checkpoint()
            retire()
        writer.meta['metadata'].update(callback_overflows=overflows,collector_dropped=collector.dropped,mount_error_max=max(calibration_errors,default=None));writer.close()
        if live_slam is not None:live_slam.save_map(writer.out/'live_map')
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
        if world is not None and old is not None:world.apply_settings(old);world.set_weather(old_weather)
        ctx.revoke()

def evaluate(record,out,config,*,use_live=False):
    """Never send GT to SLAM. Score ALL expected frames in the online denominator."""
    rec=Recording(record);out=Path(out);out.mkdir(parents=True,exist_ok=False);slam=MultiCameraSLAM(rec.rig,max_keyframes=500);rows=[];cv2.setNumThreads(1);cv2.setRNGSeed(123)
    if use_live:
        rows=[json.loads(line) for line in (rec.root/'live_predictions.jsonl').read_text(encoding='utf-8').splitlines()]
        if [(r['seq'],str(r['stamp_ns'])) for r in rows]!=[(f['seq'],str(f['stamp_ns'])) for f in rec.meta['frames']]:raise ValueError('live prediction IDs must match every scheduled frame')
    else:
        for seq,stamp,images in rec.observations():
            e=slam.step(seq,stamp,images);rows.append({'seq':seq,'state':e.state,'pose':None if e.T_map_base is None else e.T_map_base.tolist(),**e.diagnostics})
    truth=[rec.truth(r['seq']) for r in rows];origin=se3_inv(truth[0]) if truth else np.eye(4);good=0;errors=[];angles=[]
    for r,T in zip(rows,truth):
        T=origin@T;r['truth']=T.tolist();r['success']=False
        if r['pose'] is not None:
            E=np.array(r['pose']);err=float(np.linalg.norm(E[:3,3]-T[:3,3]));angle=float(np.linalg.norm(se3_log(se3_inv(T)@E)[3:])*180/np.pi);errors.append(err);angles.append(angle);r.update(translation_error_m=err,rotation_error_deg=angle);r['success']=err<=config['max_frame_position_error_m'] and angle<=config['max_frame_rotation_error_deg'];good+=r['success']
    n=len(rows);travel=float(sum(np.linalg.norm(b[:3,3]-a[:3,3]) for a,b in zip(truth,truth[1:])))
    coverage=len(errors)/max(n,1);rate=good/max(n,1);dual=sum(r.get('views_used',0)>=2 for r in rows)/max(n,1);latency=float(np.percentile([r['latency_ms'] for r in rows],95)) if n else None
    summary={'source':rec.meta['source'],'execution_mode':'live_capture' if use_live else 'offline_replay','frames':n,'success_frames':good,'success_rate':rate,'coverage':coverage,'dual_pair_frame_fraction':dual,'online_translation_rmse_m':float(np.sqrt(np.mean(np.square(errors)))) if errors else None,'online_rotation_rmse_deg':float(np.sqrt(np.mean(np.square(angles)))) if angles else None,'travel_m':travel,'p95_ms':latency,'loops':max((r.get('loop_count',0) for r in rows),default=0),'recoveries':sum(r['state']=='RELOCALIZED' for r in rows),'config':config,'gate_passed':bool(rec.meta['source']=='carla_recorded' and rec.meta['complete'] and n>=config['minimum_frames'] and travel>=config['minimum_travel_m'] and rate>=config['minimum_success_rate'] and coverage>=config['minimum_success_rate'] and dual>=config['minimum_dual_pair_frame_fraction'] and rec.meta['metadata'].get('mount_error_max') is not None and rec.meta['metadata']['mount_error_max']<=1e-3),'independent_real_world_validation':False}
    write_json(out/'frames.json',rows);write_json(out/'metrics.json',summary)
    if use_live:
        import shutil
        shutil.copytree(rec.root/'live_map',out/'map')
    else:slam.save_map(out/'map')
    return summary

def main():
    p=argparse.ArgumentParser();sub=p.add_subparsers(dest='cmd',required=True);c=sub.add_parser('capture');c.add_argument('--out',required=True);c.add_argument('--town',default='Town03');c.add_argument('--seed',type=int,default=42);c.add_argument('--frames',type=int,default=600);c.add_argument('--weather',choices=['clear','rain','fog','night'],default='clear');c.add_argument('--traffic',type=int,default=0);c.add_argument('--dedicated',action='store_true');c.add_argument('--live',action='store_true');c.add_argument('--port',type=int,default=2000);c.add_argument('--xodr');c.add_argument('--start',type=float,nargs=2);c.add_argument('--goal',type=float,nargs=2);e=sub.add_parser('evaluate');e.add_argument('--record',required=True);e.add_argument('--out',required=True);e.add_argument('--config',default='configs/research/multicam_carla_gate.json');e.add_argument('--use-live',action='store_true');a=p.parse_args()
    if a.cmd=='capture':capture(a.out,town=a.town,seed=a.seed,frames=a.frames,weather=a.weather,traffic=a.traffic,dedicated=a.dedicated,xodr=a.xodr,start=a.start,goal=a.goal,live=a.live,port=a.port)
    else:print(json.dumps(evaluate(a.record,a.out,json.loads(Path(a.config).read_text()),use_live=a.use_live),indent=2))
if __name__=='__main__':main()
