import json
from pathlib import Path
import cv2,numpy as np,pytest
from aether_adas.research.core import se3_inv,se3_log
from aether_adas.research.modules.m01_multicam_slam.engine import Rig,CAMERAS,MultiCameraSLAM
from aether_adas.research.modules.m01_multicam_slam.synthetic import sequence
from aether_adas.research.modules.m01_multicam_slam.carla_runner import Writer,Recording,evaluate,capture
from aether_adas.research.modules.m05_simulation.carla_adapter import FrameCollector

@pytest.fixture(scope='module')
def observations():
    cv2.setNumThreads(1);cv2.setRNGSeed(123)
    return list(sequence(701,33,'clear'))[:5]

def test_rig_right_handed_rectified_both_pairs():
    rig=Rig()
    for v in ('front','rear'):
        l=rig.extrinsic(v+'_left');r=rig.extrinsic(v+'_right');d=se3_inv(l)@r
        assert np.allclose(d[:3,:3],np.eye(3));assert np.allclose(d[:3,3],[rig.baseline_m,0,0]);assert np.isclose(np.linalg.det(l[:3,:3]),1)
    assert np.allclose(rig.extrinsic('front_left')[:3,2],-rig.extrinsic('rear_left')[:3,2])

def test_invalid_rig():
    with pytest.raises(ValueError):Rig(baseline_m=0)

def test_four_camera_tracking_and_export(observations,tmp_path):
    slam=MultiCameraSLAM()
    for seq,stamp,images,T in observations:
        e=slam.step(seq,stamp,images);assert e.T_map_base is not None
        assert np.linalg.norm(e.T_map_base[:3,3]-T[:3,3])<.15
        assert e.diagnostics['views_used']==2
        assert e.to_f00_transform().child_frame=='camera_rig'
        assert e.to_f00_transform().covariance6x6 is None
    assert len(slam.keyframes)>=2 and len(slam.map_points())>100
    slam.save_map(tmp_path/'map');loaded=MultiCameraSLAM.load_map(tmp_path/'map')
    seq,stamp,images,T=observations[2];e=loaded.step(0,0,images)
    assert e.state=='RELOCALIZED' and np.linalg.norm(e.T_map_base[:3,3]-T[:3,3])<.15
    assert np.allclose(loaded.map_points(),slam.map_points())

def test_outage_and_recovery(observations):
    slam=MultiCameraSLAM();i,t,im,T=observations[0];assert slam.step(i,t,im).state=='INIT'
    assert slam.step(1,100000000,{}).T_map_base is None
    i,t,im,T=observations[2];e=slam.step(i,t,im);assert e.state=='RELOCALIZED';assert e.T_map_base is not None
    with pytest.raises(ValueError):slam.step(i,t,im)
    with pytest.raises(TypeError):slam.step(i+1,True,im)

def test_rear_only_and_static_mask(observations):
    slam=MultiCameraSLAM();i,t,im,T=observations[0];slam.step(i,t,im)
    i,t,im,T=observations[1];rear={k:v for k,v in im.items() if k.startswith('rear')};e=slam.step(i,t,rear);assert e.T_map_base is not None and e.diagnostics['support']['rear']>=8 and e.diagnostics['views_used']==1
    i,t,im,T=observations[2];e=slam.step(i,t,im,{k:np.zeros(v.shape[:2],bool) for k,v in im.items() if k.endswith('left')});assert e.state=='LOST'

def test_frame_collector_four_cameras():
    c=FrameCollector(CAMERAS,4)
    for n in reversed(CAMERAS):c.add(11,n,n)
    c.add(10,CAMERAS[0],0);row,complete=c.take(11);assert complete and set(row)==set(CAMERAS)
    c.add(11,CAMERAS[0],0);assert c.dropped>=1

def test_replay_evaluator_all_frames_and_truth_separation(observations,tmp_path):
    w=Writer(tmp_path/'rec',Rig(),'synthetic_analytic',{})
    for i,t,im,T in observations:w.add(i,t,{} if i==2 else im,T)
    w.close();rec=Recording(tmp_path/'rec');assert len(list(rec.observations()))==5
    assert len(list(rec.observations())[2][2])==0
    cfg={'max_frame_position_error_m':1.,'max_frame_rotation_error_deg':3.,'minimum_frames':1,'minimum_travel_m':0.,'minimum_success_rate':.9,'minimum_dual_pair_frame_fraction':.8}
    r=evaluate(tmp_path/'rec',tmp_path/'eval',cfg);assert r['frames']==5 and r['success_frames']<=4 and r['coverage']<=.8;assert r['gate_passed'] is False
    assert json.loads((tmp_path/'eval'/'frames.json').read_text())[2]['pose'] is None

def test_no_unauthorized_simulator_connection(tmp_path):
    with pytest.raises(ValueError):capture(tmp_path/'never',dedicated=False)

def test_live_eval_rejects_mismatched_frames(observations,tmp_path):
    w=Writer(tmp_path/'rec',Rig(),'synthetic_analytic',{})
    i,t,im,T=observations[0];w.add(i,t,im,T);w.close()
    (tmp_path/'rec'/'live_predictions.jsonl').write_text('{"seq":123,"stamp_ns":"0"}\n')
    with pytest.raises(ValueError,match='IDs must match'):evaluate(tmp_path/'rec',tmp_path/'eval',{},use_live=True)

def test_bounded_rotation_roundoff_repair():
    from aether_adas.research.modules.m01_multicam_slam.engine import _repair,se3_exp
    T=np.eye(4);T[0,0]+=2e-9;R=_repair(T);assert np.max(np.abs(R[:3,:3].T@R[:3,:3]-np.eye(3)))<1e-12
    T[0,0]+=1e-3
    with pytest.raises(ValueError):_repair(T)
    T=np.diag([-1.,1.,1.,1.])
    with pytest.raises(ValueError):_repair(T)
    assert np.allclose(se3_exp(np.zeros(6)),np.eye(4))
