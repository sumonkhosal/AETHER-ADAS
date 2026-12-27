import numpy as np
import pytest
from aether_adas.research.core.safety import SimulationContext, SafetyBoundaryViolationError
from aether_adas.research.modules.situation import PositionObservation, PlanarTracker, relative_path_conflict
from aether_adas.research.modules.situation.ego import PlanarEgoFilter
from aether_adas.research.modules.navigation import RouteFollower,NavObservation
from aether_adas.research.modules.hybrid import HybridPipeline
from aether_adas.research.modules.m01_multicam_slam.synthetic import sequence
from aether_adas.research.modules.m01_multicam_slam.robust import StereoConsistentSLAM,FrequentKeyframeSLAM,BackgroundPrioritySLAM

@pytest.mark.parametrize('engine',[StereoConsistentSLAM,FrequentKeyframeSLAM,BackgroundPrioritySLAM])
def test_backend_initial_and_blackout(engine):
    p=engine();i,t,im,_=next(sequence());a=p.step(i,t,im);assert a.T_map_base is not None
    assert p.step(i+1,t+100_000_000,{}).T_map_base is None

def test_tracker_unknown_covariance_and_revision_reset():
    p=PlanarTracker();ids=[]
    for i in range(3):
        r=p.step(i*100_000_000,[PositionObservation((1.+i*.1,0.),'car','front')]);ids.append(r[0]['id'])
    assert len(set(ids))==1 and r[0]['confirmed'] and r[0]['covariance'] is None
    new=p.step(300_000_000,[PositionObservation((1.3,0.),'car','front')],revision=1);assert new[0]['id']!=ids[0]
    with pytest.raises(ValueError):p.step(300_000_000,[])

def test_tracker_covariance_and_no_cross_camera_double_update():
    p=PlanarTracker();a=PositionObservation((1.,0.),'car','front',((.1,0.),(0.,.1)));b=PositionObservation((1.,0.),'car','rear',((.1,0.),(0.,.1)));r=p.step(0,[a,b]);assert len(r)==2
    r=p.step(100_000_000,[a,b]);assert all(np.linalg.eigvalsh(t['covariance']).min()>0 for t in r)
    assert p.step(800_000_000,[])==[]

def test_prediction_crossing_between_samples():
    assert relative_path_conflict([[0,0],[0,0]],[[-3,0],[3,0]],[1,1]);assert not relative_path_conflict([[0,0],[0,0]],[[-3,2],[3,2]],[1,1])

def test_ego_rejects_covariance_free_pose_and_correlation():
    e=PlanarEgoFilter();
    with pytest.raises(ValueError):e.step(0,pose=[0,0,0])
    with pytest.raises(ValueError):e.step(0,independent=False)
    a=e.step(0,pose=[0,0,0],pose_cov=np.eye(3)*.1,speed=0,speed_var=.1);assert a['valid'] and not a['calibrated']
    with pytest.raises(ValueError):e.step(0)

def test_route_gate_and_revoke():
    with pytest.raises(SafetyBoundaryViolationError):RouteFollower(None,[[0,0],[10,0]])
    c=SimulationContext.create(run_id='test',simulator_backend='kinematic_fixture',seed=1);p=RouteFollower(c,[[0,0],[10,0]]);r=p.step(NavObservation(0,(0,0),0,1,None));assert r.acceleration_mps2<0 and r.reason=='UNKNOWN_OBSERVATION';c.revoke()
    with pytest.raises(SafetyBoundaryViolationError):p.step(NavObservation(100_000_000,(0,0),0,0,100))

def test_route_obstacle_hysteresis():
    c=SimulationContext.create(run_id='test',simulator_backend='kinematic_fixture',seed=1);p=RouteFollower(c,[[0,0],[10,0]])
    try:
        a=p.step(NavObservation(0,(0,0),0,1,3.4));b=p.step(NavObservation(100_000_000,(0,0),0,0,4.0));d=p.step(NavObservation(200_000_000,(0,0),0,0,5.));assert a.target_speed_mps==b.target_speed_mps==0 and d.target_speed_mps>0
    finally:c.revoke()

def test_hybrid_adapter_no_pose_no_risk():
    p=HybridPipeline(enable_situation=True);r,a=p.step(0,0,{});assert r['situation']['status']=='UNAVAILABLE' and r['risk']['status']=='UNAVAILABLE'

def test_hybrid_adapter_real_stereo_and_fixture_detection():
    from aether_adas.research.modules.m09_detection.core import Raw
    class Detector:
        name='test_only';input_size=320
        def predict(self,images,size,confidence):return [[Raw((180.,85.,245.,145.),'car',.9)] for _ in images]
    p=HybridPipeline(enable_situation=True,detector_backend=Detector());i,t,im,_=next(sequence());r,a=p.step(i,t,im);assert r['situation']['status']=='EXPERIMENTAL' and r['situation']['risk_probability'] is None and r['risk']['status']=='UNAVAILABLE';assert r['situation']['tracks'];assert all(x['covariance'] is None for x in r['situation']['tracks'])

def test_conditional_probability_respects_joint_correlation():
    from aether_adas.research.modules.situation.core import conditional_cv_risk
    from scipy.stats import norm
    e=np.zeros(4);a=np.array([1.5,0,0,0]);P=np.zeros((8,8));P[4,4]=.25
    assert conditional_cv_risk(e,a,None,[1,1])['probability'] is None
    r=conditional_cv_risk(e,a,P,[1,1],samples=30000);exact=norm.cdf(-1)-norm.cdf(-5);assert abs(r['probability']-exact)<.015 and not r['calibrated']
    # Perfectly correlated position errors cancel; independent addition would not.
    P[0,0]=P[0,4]=P[4,0]=.25
    assert conditional_cv_risk(e,a,P,[1,1])['probability']==0

def test_shape_mismatch_rejected():
    with pytest.raises(ValueError):relative_path_conflict([[0,0]],[[-3,0],[3,0]],[1,1])

def test_two_separated_objects_keep_identity():
    p=PlanarTracker();rng=np.random.default_rng(515);first=None
    for i in range(50):
        expected=[np.array([.1*i,-2.]),np.array([-.05*i,2.])];obs=[PositionObservation(tuple(q+rng.normal(0,.05,2)),'car','front',((.0025,0),(0,.0025))) for q in expected];r=p.step(i*100_000_000,obs)
        ids={np.sign(x['state'][1]):x['id'] for x in r if x['confirmed']}
        if i==4:first=ids
        if i>=4:assert ids==first
