import json
from pathlib import Path
import cv2,numpy as np,pytest
from aether_adas.research.modules.hybrid.backends import letterbox,decode_yolov8,YoloV8Native,DepthAnythingSmall
from aether_adas.research.modules.hybrid.pipeline import HybridPipeline,conservative_mask,rig_registry
from aether_adas.research.modules.m09_detection.core import Raw,Detector,Config,FrameRef
from aether_adas.research.modules.m01_multicam_slam import Rig,MultiCameraSLAM
from aether_adas.research.modules.m01_multicam_slam.synthetic import sequence
from aether_adas.research.core import MessageType,MetricValidationStatus
from aether_adas.research.core.model_registry import ModelSecurityError

ROOT=Path(__file__).resolve().parents[3]
CFG=json.loads((ROOT/'configs/research/hybrid_profile.json').read_text())

class BoxFixture:
    name='test_fixture_only';input_size=320
    def predict(self,images,size,confidence):return [[Raw((10.,15.,32.,38.),'person',.9),Raw((100.,20.,120.,40.),'traffic light',.8)] for _ in images]

class FailureFixture:
    name='test_failure_only';input_size=320
    def predict(self,*args):raise RuntimeError('test')

class FlatRelativeFixture:
    name='test_relative_only'
    def infer(self,im):return np.ones(im.shape[:2],np.float32)


def first():return next(sequence())[:3]


def test_letterbox_decode_and_coco_id():
    im=np.zeros((100,200,3),np.uint8);_,tr=letterbox(im,320);a=np.zeros((1,84,2),np.float32);a[0,:4,0]=[80,120,64,32];a[0,6,0]=.8
    box=decode_yolov8(a,tr,im.shape[:2],.25)[0];assert box.label=='car';assert np.allclose(box.box,(30,15,70,35));assert not decode_yolov8(a,tr,im.shape[:2],.9)
    with pytest.raises(ValueError):decode_yolov8(np.zeros((1,85,2)),tr,im.shape[:2],.25)


def test_mask_true_exclude_to_true_keep():
    im=np.zeros((192,320,3),np.uint8);d=Detector(BoxFixture(),Config(mode='full',full_size=320)).detect(im,FrameRef('front_left','0',0)).detections;m=conservative_mask(d,im.shape[:2]);assert m.reject_mask[20,20] and not m.reject_mask[25,110];assert not (~m.map_exclude_mask)[20,20]


def test_joint_pipeline_contracts_and_no_fake_metric():
    p=HybridPipeline(detector_backend=BoxFixture(),relative_depth_backend=FlatRelativeFixture(),strict_detector=True,use_anchored_bev=True,neural_stereo_check=True);r,a=p.step(*first());assert r['slam_state']=='INIT';assert len(r['detection_envelopes'])==4;assert len(r['depth_envelopes'])==2;assert all(x['state']=='REJECTED' for x in r['anchor_status'].values());assert not r['anchored_depth_envelopes'];assert all(x['metric_validation_status']=='RELATIVE_SCALE' for x in r['relative_depth_envelopes'].values());assert all(x['metric_validation_status']=='METRIC_UNVALIDATED' for x in r['depth_envelopes'].values());assert r['bev_envelope']['frame_id']=='camera_rig';assert r['bev_invariant_violations']==0;assert r['risk']['status']=='UNAVAILABLE';assert r['advisory']['authority']=='NONE';assert r['pose_envelope']['payload']['child_frame']=='camera_rig';assert not a['keep']['front_left'][20,20];assert a['keep']['front_left'][25,110];assert len({x['source_id'] for x in r['depth_envelopes'].values()})==2
    with pytest.raises(ValueError):p.step(*first())


def test_right_camera_mask_excludes_stereo_landmarks():
    seq,t,im=first();p=MultiCameraSLAM();f=p._features(im,{'front_right':np.zeros((p.rig.height,p.rig.width),bool)});assert 'front' in f;assert not np.isfinite(f['front'].xyz).all(1).any();assert np.isfinite(f['rear'].xyz).all(1).any()


def test_missing_or_failed_detection_not_faked():
    r,a=HybridPipeline(detector_backend=FailureFixture(),strict_detector=True).step(*first());assert r['slam_state']=='LOST';assert not r['detection_envelopes'];assert all(d['detector']=='FAILED' for d in r['detection_status'].values());assert r['health']['state']!='OK'
    p=HybridPipeline();r,a=p.step(0,0,{});assert r['slam_state']=='LOST';assert r['bev_envelope'] is None;assert not r['depth_envelopes'];assert not r['pose']


def test_model_registry_owner_gate_and_checksum():
    a=CFG['detector'];p=ROOT/a['path']
    with pytest.raises(ModelSecurityError):YoloV8Native(p,a['sha256'],approved=False)
    with pytest.raises(ModelSecurityError):YoloV8Native(p,'0'*64,approved=True)


def test_fixed_native_weights_and_depth_actual_cpu():
    torch=pytest.importorskip('torch');pytest.importorskip('safetensors');pytest.importorskip('torchvision');torch.set_num_threads(2);cv2.setNumThreads(1)
    a,b=CFG['detector'],CFG['depth'];y=YoloV8Native(ROOT/a['path'],a['sha256'],approved=True,input_size=320);d=DepthAnythingSmall(ROOT/b['path'],b['sha256'],vendor_dir=ROOT/b['vendor_dir'],approved=True,input_size=224)
    s,t,images=first();raw=y.predict([images['front_left']],320,.25);assert len(raw)==1;dep=d.infer(images['front_left']);assert dep.shape==(192,320) and np.isfinite(dep).all();assert np.ptp(dep)>0
    r,art=HybridPipeline(detector_backend=y,relative_depth_backend=d,strict_detector=True,neural_stereo_check=True).step(s,t,images);assert all(x['detector']=='OK' for x in r['detection_status'].values());assert len(r['relative_depth_envelopes'])==2;assert r['slam_state']=='INIT'


def test_carla_gate_rejects_synthetic_even_with_perfect_pose():
    from scripts.hybrid_run import carla_gate
    class Rec:meta={'source':'synthetic_analytic','complete':True,'metadata':{'mount_error_max':0.}}
    assert not carla_gate({'frames_expected':999,'travel_m':999,'success_fraction':1.,'coverage':1.,'dual_pair_frame_fraction':1.},Rec(),json.loads((ROOT/'configs/research/multicam_carla_gate.json').read_text()))
