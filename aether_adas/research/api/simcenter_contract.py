"""Local-only Simulation Center configuration, independent of CARLA and models."""
from pathlib import Path
import json, os, re, sys, socket, importlib.util, shutil
from typing import Literal
from pydantic import BaseModel, ConfigDict, Field, model_validator
TOWNS=('Town01','Town02','Town03','Town04','Town05','Town07','Town10HD','Hannover-Braunschweig')
FAULTS=('none','front_dropout','all_blackout','blur')
class Experiment(BaseModel):
    model_config=ConfigDict(extra='forbid',strict=True)
    source:Literal['fixture','carla']='fixture'
    profile:Literal['classical','hybrid']='classical'
    mode:Literal['live','record_replay']='live'
    town:Literal['Town01','Town02','Town03','Town04','Town05','Town07','Town10HD','Hannover-Braunschweig']='Town03'
    weather:Literal['clear','rain','fog','night']='clear'
    seed:int=Field(default=21,ge=0,le=2**31-1)
    frames:int=Field(default=33,ge=8,le=1200)
    traffic:int=Field(default=0,ge=0,le=20)
    fault:Literal['none','front_dropout','all_blackout','blur']='none'
    driver:Literal['traffic_manager','aether_pilot']='traffic_manager'
    approve_experimental:bool=False
    approve_models:bool=False
    dedicated:bool=False
    @model_validator(mode='after')
    def validate_options(self):
        if self.profile=='hybrid' and not self.approve_models:raise ValueError('explicit approval of local model weights and licenses required')
        if self.source=='carla' and not self.dedicated:raise ValueError('dedicated local simulator permission required (world will be replaced)')
        if self.driver=='aether_pilot' and (not self.approve_experimental or self.source!='carla' or self.mode!='live' or self.traffic!=0 or self.weather!='clear' or self.fault!='none' or self.frames<300 or self.town=='Hannover-Braunschweig'):raise ValueError('experimental control requires explicit approval, CARLA live, clear empty standard town, no faults, and 300–1200 ticks')
        if self.source=='fixture' and (self.weather!='clear' or self.traffic or self.town!='Town03'):raise ValueError('fixture supports only its own analytic scene, not CARLA maps/weather/traffic')
        return self

def atomic_json(path,value):
    p=Path(path);tmp=p.with_name(p.name+'.tmp');tmp.write_text(json.dumps(value,allow_nan=False,indent=2),encoding='utf-8');os.replace(tmp,p)
def load_json(path):return json.loads(Path(path).read_text(encoding='utf-8'))
def probe_client(port):
    result={'python':sys.version.split()[0],'client_installed':importlib.util.find_spec('carla') is not None,'connected':False,'port':port,'supported_version':'0.9.16','gpu_visible':Path('/dev/nvidia0').exists() or shutil.which('nvidia-smi') is not None}
    if not result['client_installed']:
        result['reason']='CARLA client missing; install matching 0.9.16 wheel in Python 3.10–3.12';return result
    try:
        import carla
        c=carla.Client('127.0.0.1',port);c.set_timeout(2.0);result['client_version']=c.get_client_version();result['server_version']=c.get_server_version();result['connected']=result['client_version']==result['server_version']=='0.9.16'
        if not result['connected']:result['reason']='Client/server version mismatch'
        else:result['maps']=[x.rsplit('/',1)[-1] for x in c.get_available_maps()]
    except Exception as e:result['reason']=str(e)
    return result

def storage_required(frames,width=320,height=192):
    # Four uncompressed BGR cameras, conservative 2x allowance + 512 MiB reserve.
    return 2*frames*4*width*height*3+512*1024**2

def apply_fault(index,images,frames,fault):
    """Deterministic observation corruption, never modifies truth or source buffers."""
    if not frames//3<=index<frames//3+max(1,frames//8):return dict(images)
    if fault=='front_dropout':return {k:v for k,v in images.items() if not k.startswith('front')}
    if fault=='all_blackout':return {}
    if fault=='blur':
        import cv2
        return {k:cv2.GaussianBlur(v,(7,7),2.) for k,v in images.items()}
    return dict(images)


def validate_endpoints(start,goal):
    if start is None or goal is None or len(start)!=2 or len(goal)!=2:raise ValueError('explicit route endpoints (latitude longitude) required')
    import math
    for lat,lon in (start,goal):
        if not math.isfinite(lat) or not math.isfinite(lon) or not (52.20<=lat<=52.48 and 9.62<=lon<=10.67):raise ValueError('endpoints outside declared corridor')
    if tuple(start)==tuple(goal):raise ValueError('identical route endpoints')
    return list(start),list(goal)
