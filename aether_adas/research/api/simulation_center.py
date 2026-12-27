"""Local-only AETHER simulation management and live experiment dashboard."""
from contextlib import asynccontextmanager
import argparse, json, os, re, secrets, socket, subprocess, sys, threading, time
from pathlib import Path
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import FileResponse, HTMLResponse, JSONResponse
from .simcenter_contract import Experiment,atomic_json,load_json,probe_client,validate_endpoints
ROOT=Path(__file__).resolve().parents[3]
TERMINAL={'COMPLETED','FAILED','BLOCKED','CANCELLED'}
RUN_ID=re.compile(r'[0-9]{8}T[0-9]{6}_[a-f0-9]{8}')
PREVIEW=re.compile(r'[0-9]{8,12}_(?:(?:front|rear)_(?:left|right)_(?:rgb|mask|stereo|relative|anchored)|bev)\.jpg')

def port_open(port):
    with socket.socket() as s:
        s.settimeout(.2);return s.connect_ex(('127.0.0.1',port))==0

class Manager:
    def __init__(self,runs,port=2000,carla_root=None,xodr=None,experimental=False,start=None,goal=None):
        self.runs=Path(runs).resolve();self.runs.mkdir(parents=True,exist_ok=True);self.port=port;self.carla_root=Path(carla_root).resolve() if carla_root else None;self.xodr=Path(xodr).resolve() if xodr else None
        self.experimental=experimental
        self.endpoints=validate_endpoints(start,goal) if xodr and start is not None and goal is not None else None
        self.lock=threading.RLock();self.worker=None;self.active=None;self.server=None
    def busy(self):return self.worker is not None and self.worker.poll() is None
    def folder(self,rid):
        if not RUN_ID.fullmatch(rid):raise HTTPException(404,'unknown run')
        p=self.runs/rid
        if not p.is_dir() or p.is_symlink() or p.resolve().parent!=self.runs:raise HTTPException(404,'unknown run')
        return p
    def status(self,rid):
        p=self.folder(rid)
        state=load_json(p/'status.json') if (p/'status.json').is_file() else {'state':'STARTING','run_id':rid,'processed':0,'captured':0}
        if rid==self.active and not self.busy() and state['state'] not in TERMINAL:state.update(state='FAILED',reason='experiment process exited without terminal status');atomic_json(p/'status.json',state)
        if rid!=self.active and state['state'] not in TERMINAL:state.update(state='INTERRUPTED',reason='run is not owned by this studio instance')
        state['pause_requested']=(p/'pause.request').exists();state['stop_requested']=(p/'stop.request').exists();return state
    def start(self,cfg):
        with self.lock:
            if self.busy():raise HTTPException(409,'an experiment is already active')
            if cfg.driver=='aether_pilot' and not self.experimental:raise HTTPException(409,'experimental CARLA navigation is disabled; launch with explicit --enable-experimental-control')
            if cfg.source=='carla' and cfg.town=='Hannover-Braunschweig' and (not self.xodr or not self.xodr.is_file() or self.endpoints is None):raise HTTPException(409,'provide verified local OpenDRIVE file at studio launch')
            rid=time.strftime('%Y%m%dT%H%M%S')+'_'+secrets.token_hex(4);p=self.runs/rid;p.mkdir();atomic_json(p/'request.json',cfg.model_dump());atomic_json(p/'status.json',{'state':'STARTING','run_id':rid,'source':cfg.source,'profile':cfg.profile,'requested_frames':cfg.frames,'processed':0,'captured':0,'driver':('AETHER experimental low-speed pilot' if cfg.driver=='aether_pilot' else 'CARLA Traffic Manager') if cfg.source=='carla' else 'prescribed analytical trajectory','gate_passed':False})
            command=[sys.executable,'-m','scripts.simulation_center_worker','--folder',str(p),'--port',str(self.port)]
            if cfg.town=='Hannover-Braunschweig':
                command+=['--xodr',str(self.xodr),'--start',*map(str,self.endpoints[0]),'--goal',*map(str,self.endpoints[1])]
            with (p/'worker.log').open('wb') as log:
                self.worker=subprocess.Popen(command,cwd=ROOT,stdout=log,stderr=subprocess.STDOUT)
            self.active=rid;return self.status(rid)
    def action(self,rid,action):
        with self.lock:
            if rid!=self.active or not self.busy() or self.status(rid)['state'] in TERMINAL:raise HTTPException(409,'run is not active')
            p=self.folder(rid)
            if action=='pause':(p/'pause.request').touch()
            elif action=='resume':(p/'pause.request').unlink(missing_ok=True)
            elif action=='stop':(p/'stop.request').touch();(p/'pause.request').unlink(missing_ok=True)
            else:raise HTTPException(404,'unknown action')
            return self.status(rid)
    def launch_server(self):
        with self.lock:
            if self.busy() or port_open(self.port) or (self.server and self.server.poll() is None):raise HTTPException(409,'port busy or simulator already running')
            if not self.carla_root:raise HTTPException(409,'configure --carla-root at startup; download the official server first')
            exe=self.carla_root/('CarlaUE4.exe' if os.name=='nt' else 'CarlaUE4.sh')
            if not exe.is_file():raise HTTPException(409,'CARLA launcher not found in configured directory')
            # Configured by the local operator, never supplied by a browser or run through a shell.
            args=[str(exe),'-quality-level=Low',f'-carla-rpc-port={self.port}','-windowed','-ResX=800','-ResY=600']
            with (self.runs/'carla_server.log').open('ab') as log:self.server=subprocess.Popen(args,cwd=self.carla_root,stdout=log,stderr=subprocess.STDOUT)
            return {'state':'STARTING','owned':True,'pid':self.server.pid,'note':'Wait for matching client connection; renderer not verified'}
    def stop_server(self):
        with self.lock:
            if self.busy():raise HTTPException(409,'stop the experiment first and wait for cleanup')
            if not self.server or self.server.poll() is not None:raise HTTPException(409,'no server process owned by studio; external server untouched')
            self.server.terminate();return {'state':'STOP_REQUESTED','owned':True}
    def shutdown(self):
        with self.lock:
            if self.busy():
                p=self.folder(self.active);(p/'stop.request').touch();(p/'pause.request').unlink(missing_ok=True)
                try:self.worker.wait(timeout=20)
                except subprocess.TimeoutExpired:return  # avoid killing a worker mid-CARLA cleanup
            if self.server and self.server.poll() is None:self.server.terminate()

def create_app(runs,port=2000,carla_root=None,xodr=None,experimental=False,start=None,goal=None):
    manager=Manager(runs,port,carla_root,xodr,experimental,start,goal);token=secrets.token_urlsafe(32)
    @asynccontextmanager
    async def lifespan(app):
        yield
        manager.shutdown()
    app=FastAPI(title='AETHER Simulation Center',version='0.4.0',lifespan=lifespan,docs_url=None,redoc_url=None,openapi_url=None);app.state.manager=manager
    @app.middleware('http')
    async def local_only(req:Request,call_next):
        # Host check mitigates DNS rebinding; mutation token mitigates cross-site requests.
        host=req.headers.get('host','').split(':')[0]
        if host not in ('127.0.0.1','localhost'):return JSONResponse({'detail':'loopback host required'},403)
        if req.method not in ('GET','HEAD') and not secrets.compare_digest(req.headers.get('x-aether-token',''),token):return JSONResponse({'detail':'invalid local session token'},403)
        res=await call_next(req);res.headers['Cache-Control']='no-store';res.headers['X-Content-Type-Options']='nosniff';res.headers['X-Frame-Options']='DENY';return res
    @app.get('/')
    def home():return HTMLResponse(Path(__file__).with_name('simulation_center.html').read_text(encoding='utf-8').replace('__AETHER_SESSION_TOKEN__',token))
    @app.get('/evidence/{page}')
    def evidence(page:str):
        names={'hybrid':'AETHER_Hybrid_Demo.html','navigation':'AETHER_Navigation_Benchmarks.html'}
        if page not in names:raise HTTPException(404)
        f=ROOT.parent/names[page]
        if not f.is_file():raise HTTPException(404)
        return FileResponse(f,media_type='text/html')
    @app.get('/api/v2/simulation/capabilities')
    def capabilities():return {'maps':['Town01','Town02','Town03','Town04','Town05','Town07','Town10HD'],'imported_corridor_configured':bool(manager.xodr and manager.xodr.is_file() and manager.endpoints),'sources':['fixture','carla'],'profiles':['classical','hybrid'],'modes':['live','record_replay'],'faults':['none','front_dropout','all_blackout','blur'],'driver':'CARLA Traffic Manager by default; optional unverified low-speed pilot','autonomous_carla_control_validated':False,'experimental_pilot_enabled':manager.experimental,'server_launcher_configured':bool(manager.carla_root),'owned_server_running':bool(manager.server and manager.server.poll() is None),'active_run':manager.active,'busy':manager.busy()}
    @app.get('/api/v2/simulation/preflight')
    def preflight():return probe_client(port)
    @app.post('/api/v2/simulation/server/start')
    def start_server():return manager.launch_server()
    @app.post('/api/v2/simulation/server/stop')
    def stop_server():return manager.stop_server()
    @app.post('/api/v2/experiments/start')
    def start(cfg:Experiment):return manager.start(cfg)
    @app.get('/api/v2/experiments')
    def list_runs():return [manager.status(p.name) for p in sorted(manager.runs.iterdir(),reverse=True)[:100] if p.is_dir() and not p.is_symlink() and RUN_ID.fullmatch(p.name)]
    @app.get('/api/v2/experiments/{rid}')
    def status(rid:str):return manager.status(rid)
    @app.post('/api/v2/experiments/{rid}/{action}')
    def action(rid:str,action:str):return manager.action(rid,action)
    @app.get('/api/v2/experiments/{rid}/latest')
    def latest(rid:str):
        p=manager.folder(rid)/'results/latest.json';return load_json(p) if p.is_file() else None
    def completed_rows(rid):
        p=manager.folder(rid)/'results/frames.json'
        if manager.status(rid)['state']!='COMPLETED' or not p.is_file():raise HTTPException(409,'replay is available after a completed experiment')
        return load_json(p)
    @app.get('/api/v2/experiments/{rid}/timeline')
    def timeline(rid:str):return [{'seq':r['seq'],'stamp_ns':r['stamp_ns'],'success':r['success']} for r in completed_rows(rid)]
    @app.get('/api/v2/experiments/{rid}/frame/{seq}')
    def replay_frame(rid:str,seq:int):
        rows=completed_rows(rid);prefix=[];current=None
        for r in rows:
            prefix.append(r)
            if r['seq']==seq:current=r;break
        if current is None:raise HTTPException(404,'unknown frame')
        r=current;files=sorted(p.name for p in (manager.folder(rid)/'results/preview').glob(f'{seq:08d}_*.jpg'))
        return {'seq':seq,'stamp_ns':r['stamp_ns'],'images':files,'state':r['slam_state'],'pose':r['pose'],'health':r['health'],'risk':r['risk'],'timing_ms':r['timing_ms'],'cameras':r['cameras'],'detections':sum(x.get('detections',0) for x in r['detection_status'].values()),'depth_valid_fraction':r['depth_valid_fraction'],'bev_unknown_fraction':r['bev_unknown_fraction'],'trajectory':[[x['pose'][0][3],x['pose'][1][3]] if x['pose'] is not None else None for x in prefix],'reference_trajectory':[[x['truth'][0][3],x['truth'][1][3]] for x in prefix],'success':r['success'],'position_error_m':r.get('position_error_m'),'rotation_error_deg':r.get('rotation_error_deg')}
    @app.get('/api/v2/experiments/{rid}/preview/{name}')
    def preview(rid:str,name:str):
        if not PREVIEW.fullmatch(name):raise HTTPException(404)
        p=manager.folder(rid)/'results/preview'/name
        if not p.is_file() or p.is_symlink():raise HTTPException(404)
        return FileResponse(p,media_type='image/jpeg')
    @app.get('/api/v2/experiments/{rid}/report/{kind}')
    def report(rid:str,kind:str):
        names={'metrics':'results/metrics.json','csv':'results/metrics_frames.csv','frames':'results/frames.json','config':'request.json','thresholds':'thresholds.json','preflight':'preflight.json','log':'worker.log','navigation':'record/navigation_metrics.json','controls':'record/control_log.json'}
        if kind not in names:raise HTTPException(404)
        p=manager.folder(rid)/names[kind]
        if not p.is_file():raise HTTPException(404)
        return FileResponse(p,filename=p.name)
    return app

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--runs',default='../Simulation_Runs');p.add_argument('--port',type=int,default=8898);p.add_argument('--carla-port',type=int,default=2000);p.add_argument('--carla-root');p.add_argument('--xodr');p.add_argument('--start',type=float,nargs=2);p.add_argument('--goal',type=float,nargs=2);p.add_argument('--enable-experimental-control',action='store_true');a=p.parse_args()
    import uvicorn;uvicorn.run(create_app(a.runs,a.carla_port,a.carla_root,a.xodr,a.enable_experimental_control,a.start,a.goal),host='127.0.0.1',port=a.port)
if __name__=='__main__':main()
