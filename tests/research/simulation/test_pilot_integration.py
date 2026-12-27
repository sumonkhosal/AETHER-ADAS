import json,sys
from pathlib import Path
import numpy as np
import pytest
from fastapi.testclient import TestClient
from aether_adas.research.modules.m05_simulation.synthetic import generate
from aether_adas.research.modules.m05_simulation.recording import Recording, Observation, Rig, Writer
from aether_adas.research.modules.m05_simulation.pipeline import run, Pipeline
from aether_adas.research.modules.m05_simulation.carla_adapter import FrameCollector,decode_depth_bgra,capture
from aether_adas.research.modules.m05_simulation.map_import import check_osm
from aether_adas.research.benchmarks.trajectory import PoseSample,evaluate_trajectory,umeyama_alignment
from aether_adas.research.api.studio import create_app

@pytest.fixture(scope='module')
def replay(tmp_path_factory):
    root=tmp_path_factory.mktemp('pilot'); case=root/'case'; case.mkdir(); rec=generate(case/'recording',seed=42,frames=8); m=run(rec,case/'results'); return root,case,m

def test_real_stereo_depth_and_pose(replay):
    _,case,m=replay; assert m['depth_coverage']>=.55 and m['depth_absrel']<.15
    assert m['trajectory']['tracking_availability']==1. and m['trajectory']['unaligned_ate_trans_rmse_m']<.25
    assert m['bev_valid_frames']==8 and m['bev_unknown_invariant_violations']==0
    rows=json.loads((case/'results/frames.json').read_text()); assert len(rows[0]['depth_envelope']['provenance']['input_keys'])==2
    assert rows[0]['depth_envelope']['metric_validation_status']=='METRIC_UNVALIDATED'
    assert rows[1]['pose_envelope']['payload']['T_odom_base']['covariance6x6'] is None

def test_blackout_failure_latch(tmp_path):
    rec=generate(tmp_path/'recording',seed=42,frames=8,condition='blackout'); m=run(rec,tmp_path/'results'); rows=json.loads((tmp_path/'results/frames.json').read_text()); assert all(r['pose_envelope'] is None and r['bev_envelope'] is None and r['depth_status']=='INVALID' for r in rows[4:]); assert m['trajectory']['tracking_availability']==.5

def test_no_groundtruth_leak(replay,tmp_path):
    _,case,_=replay; rec=Recording(case/'recording'); obs=rec.observation(0); p=Pipeline(rec.rig,'a'); a,depth,bev,T=p.step(obs); assert depth.valid_mask.any(); assert not hasattr(obs,'truth')
    # Independent evaluation cannot change predictions: deleting truth removes only metrics.
    new=tmp_path/'recording'; import shutil; shutil.copytree(case/'recording',new); shutil.rmtree(new/'ground_truth'); m=run(new,tmp_path/'results'); assert m['depth_absrel'] is None and m['trajectory'] is None
    for f in (case/'results/predictions').glob('*.npz'):
        with np.load(f) as x,np.load(tmp_path/'results/predictions'/f.name) as y:
            assert set(x.files)==set(y.files)
            for k in x.files: assert np.array_equal(x[k],y[k])

def test_exact_frame_collector_and_missing():
    c=FrameCollector(max_frames=3); c.add(4,'right','r4'); c.add(3,'left','l3'); c.add(4,'left','l4'); c.add(3,'reference_depth','d3'); c.add(3,'left','duplicate')
    a,complete=c.take(3); assert not complete and 'right' not in a; c.add(3,'right','late'); c.add(4,'reference_depth','d4'); a,complete=c.take(4); assert complete and a['right']=='r4'; assert c.dropped==2
    with pytest.raises(ValueError):c.take(3)

def test_carla_depth_channels_and_context_guard(tmp_path):
    a=np.array([[[0,0,0,255],[255,255,255,0],[1,0,0,0],[0,1,0,0],[0,0,1,0]]],np.uint8); d=decode_depth_bgra(a).ravel(); assert d[0]==0 and d[1]==1000 and d[2]/d[3]==pytest.approx(256) and d[3]/d[4]==pytest.approx(256)
    with pytest.raises(ValueError,match='dedicated'):capture(tmp_path/'no')

def test_osm_validation(tmp_path):
    p=tmp_path/'x.osm'; p.write_text('<osm version="0.6"><node id="1" lat="52.3" lon="9.8"/><node id="2" lat="52.3" lon="9.81"/><way id="3"><nd ref="1"/><nd ref="2"/><tag k="highway" v="motorway"/></way></osm>'); assert check_osm(p)['eligible_ways']==1
    p.write_text(p.read_text().replace('ref="2"','ref="9"')); pytest.raises(ValueError,check_osm,p)
    p.write_text('<!DOCTYPE osm [<!ENTITY x "bad">]><osm>&x;</osm>'); pytest.raises(ValueError,check_osm,p)

def test_degenerate_alignment_keeps_unaligned_metrics():
    pos=np.array([[0,0,0],[1,0,0],[2,0,0]],float)
    with pytest.raises(ValueError,match='unobservable'):umeyama_alignment(pos,pos)
    poses=[]
    for i,p in enumerate(pos):
        t=np.eye(4);t[:3,3]=p;poses.append(PoseSample(i*100000000,t))
    m=evaluate_trajectory(poses,poses); assert m.unaligned_ate_trans_rmse_m==0 and m.se3_ate_rot_rmse_deg is None and 'degenerate' in m.warnings[0]

def test_dashboard_api_and_missing_stream(replay):
    root,_,_=replay;c=TestClient(create_app(root)); assert c.get('/').status_code==200; assert c.get('/api/v2/status').json()['live_carla_connected'] is False
    assert len(c.get('/api/v2/experiments').json())==1; data=c.get('/api/v2/experiments/case').json(); assert len(data['frames'])==8
    assert c.get('/api/v2/experiments/case/frame/0/rgb').headers['content-type']=='image/jpeg'; assert c.get('/api/v2/experiments/case/frame/100/bev').status_code==404; assert c.get('/api/v2/experiments/case/frame/0/invalid').status_code==404

def test_reject_out_of_order_recording(tmp_path):
    w=Writer(tmp_path/'rec',Rig(),'synthetic_analytic','test'); w.append(1,1,None); pytest.raises(ValueError,w.append,1,2,None)
