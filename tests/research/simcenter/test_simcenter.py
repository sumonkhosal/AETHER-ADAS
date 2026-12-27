import json
from pathlib import Path
import numpy as np
import pytest
from fastapi.testclient import TestClient
from pydantic import ValidationError
from aether_adas.research.api.simcenter_contract import Experiment,apply_fault,storage_required,validate_endpoints,atomic_json
from aether_adas.research.api.simulation_center import create_app
from aether_adas.research.modules.navigation.carla_pilot import PilotPolicy,ControlDecision,apply_sim_command,MAX_SPEED
from aether_adas.research.modules.m01_multicam_slam.engine import CAMERAS
from aether_adas.research.core import SimulationContext

@pytest.mark.parametrize('bad',[{'frames':True},{'frames':1201},{'seed':-1},{'source':'fixture','town':'Town04'},{'source':'fixture','weather':'rain'},{'source':'carla'},{'profile':'hybrid'},{'driver':'aether_pilot'},{'foo':'bar'}])
def test_configuration_rejects_invalid(bad):
    with pytest.raises(ValidationError):Experiment.model_validate(bad)

def test_configuration_pilot_limits():
    p={'source':'carla','dedicated':True,'driver':'aether_pilot','approve_experimental':True,'frames':400}
    assert Experiment.model_validate(p).driver=='aether_pilot'
    for k,v in [('traffic',1),('weather','rain'),('mode','record_replay'),('fault','all_blackout'),('town','Hannover-Braunschweig'),('frames',20)]:
        with pytest.raises(ValidationError):Experiment.model_validate({**p,k:v})

def test_faults_preserve_inputs_and_missingness():
    a={n:np.arange(60,dtype=np.uint8).reshape(4,5,3) for n in CAMERAS};before={k:v.copy() for k,v in a.items()}
    assert len(apply_fault(0,a,24,'front_dropout'))==4
    assert set(apply_fault(8,a,24,'front_dropout'))=={n for n in CAMERAS if n.startswith('rear')}
    assert apply_fault(8,a,24,'all_blackout')=={}
    b=apply_fault(8,a,24,'blur');assert all(np.array_equal(a[k],before[k]) and b[k].shape==a[k].shape for k in a)

def test_corridor_coordinates():
    assert validate_endpoints([52.37,9.78],[52.29,10.51])==([52.37,9.78],[52.29,10.51])
    for a,b in [(None,None),([52.37,9.78],[52.37,9.78]),([float('nan'),9.78],[52.29,10.51]),([50,10],[52.29,10.51])]:
        with pytest.raises(ValueError):validate_endpoints(a,b)

def test_atomic_status(tmp_path):
    f=tmp_path/'status.json';atomic_json(f,{'state':'STARTING'});atomic_json(f,{'state':'COMPLETED'});assert json.loads(f.read_text())=={'state':'COMPLETED'};assert not (tmp_path/'status.json.tmp').exists()
    assert storage_required(300)>storage_required(33)

def test_api_disabled_pilot_and_external_stop(tmp_path):
    with TestClient(create_app(tmp_path),base_url='http://127.0.0.1') as c:
        import re
        token=re.search("const token='([^']+)'",c.get('/').text).group(1);h={'X-Aether-Token':token}
        p={'source':'carla','dedicated':True,'driver':'aether_pilot','approve_experimental':True,'frames':400}
        assert c.post('/api/v2/experiments/start',json=p,headers=h).status_code==409
        assert c.post('/api/v2/simulation/server/stop',json={},headers=h).status_code==409
        assert c.post('/api/v2/experiments/start',json={}).status_code==403
        assert c.get('/api/v2/experiments/unknown').status_code==404

@pytest.fixture
def context():
    c=SimulationContext.create(run_id='pilot_test',simulator_backend='carla_0.9.16_navigation_pilot',seed=21)
    yield c;c.revoke()

def summary(f,**kw):
    return {'seq':f,'stamp_ns':str(f*100_000_000),'pose':np.eye(4).tolist(),'slam_state':'OK','slam_diagnostics':{'views_used':2},'cameras':list(CAMERAS),**kw}

def route():return np.c_[np.linspace(0,12,25),np.linspace(0,1.5,25)]

def test_policy_sign_and_bound(context):
    p=PilotPolicy(context,route());d=p.decide(summary(1),acquired_frame=1,current_frame=3,speed_mps=0.,clearance_m=15.)
    assert not d.brake and -.30<=d.steer_carla_rad<0 and 0<d.target_speed_mps<=MAX_SPEED

@pytest.mark.parametrize('s,current,clearance,speed',[(summary(1),4,15.,.2),(summary(1,pose=None),3,15.,.2),(summary(1,slam_state='INIT'),3,15.,.2),(summary(1,cameras=list(CAMERAS)[:2]),3,15.,.2),(summary(1),3,None,.2),(summary(1),3,1.,.2),(summary(1),3,15.,4.),(summary(2),3,15.,.2),(summary(1,pose=np.zeros((4,4)).tolist()),3,15.,.2)])
def test_policy_fail_closed(context,s,current,clearance,speed):
    p=PilotPolicy(context,route());d=p.decide(s,acquired_frame=1,current_frame=current,speed_mps=speed,clearance_m=clearance);assert d.brake and d.target_speed_mps==0

def test_duplicate_frame_brakes(context):
    p=PilotPolicy(context,route());assert not p.decide(summary(1),acquired_frame=1,current_frame=3,speed_mps=.1,clearance_m=15.).brake;assert p.decide(summary(1),acquired_frame=1,current_frame=3,speed_mps=.1,clearance_m=15.).brake

class FakeCarla:
    @staticmethod
    def VehicleControl(**kw):return ('brake',kw)
    @staticmethod
    def VehicleAckermannControl(**kw):return ('ackermann',kw)
class FakeEgo:
    def __init__(self):self.commands=[]
    def apply_control(self,c):self.commands.append(c)
    def apply_ackermann_control(self,c):self.commands.append(c)

def test_simulation_only_command_mapping(context):
    e=FakeEgo();d=ControlDecision(-.1,.7,.5,False,'ROUTE_FOLLOW');apply_sim_command(FakeCarla,e,context,d);assert e.commands[-1][0]=='ackermann';assert e.commands[-1][1]['steer']==-.1
    apply_sim_command(FakeCarla,e,context,ControlDecision(0,0,-3,True,'STOP'));assert e.commands[-1][1]['brake']==1.
    with pytest.raises(ValueError):apply_sim_command(FakeCarla,e,context,ControlDecision(0,100,1,False,'bad'))
    assert e.commands[-1][1]['brake']==1.
    context.revoke()
    with pytest.raises(Exception):apply_sim_command(FakeCarla,e,context,d)

def test_non_carla_context_rejected():
    c=SimulationContext.create(run_id='fixture',simulator_backend='fixture',seed=1);e=FakeEgo()
    try:
        with pytest.raises(PermissionError):apply_sim_command(FakeCarla,e,c,ControlDecision(0,.5,.5,False,'ROUTE'))
        assert e.commands==[]
    finally:c.revoke()
