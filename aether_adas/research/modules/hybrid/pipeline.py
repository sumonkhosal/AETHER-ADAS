"""One observation-only path: M09 -> M02 -> M01/M03/M11; M07/M14 -> M08.
M10 uses F00 health checks. M15 uses evidence-only rule advisories, not an LLM.
Neural inverse depth never creates fake stereo matches. Ground truth is absent
from this API by construction. All published poses are metric-unvalidated.
"""
from dataclasses import replace,asdict
import hashlib,json,time
import cv2
import numpy as np
from ...core import (Envelope, MessageType, MessageKey, ClockDomain, TimeQuality, EnvelopeStatus,
    ScaleStatus, MetricValidationStatus, Provenance, EvaluationTier, SensorFrame, BufferRef, ImageEncoding,
    image_frame, TransformEstimate, HealthState, rotation_to_quaternion_xyzw, BevGridSpec,
    CameraIntrinsics, DistortionModel, camera_optical_frame, DepthKind, ReasonCode, validate_timestamp_ns)
from ...core.contracts import DetectionSet,Detection2D,DynamicMask
from ...core.health import HealthMonitor,HealthRule
from ..m01_multicam_slam.engine import Rig,CAMERAS,VIEWS,MultiCameraSLAM
from ..m07_calibration import CalibratedCamera,CalibrationRegistry,build_calibration_record
from ..m14_depth import CpuStereoSgbmDepthBackend
from ..m14_depth.representations import build_depth_estimate
from ..m14_depth.anchoring import estimate_scale_shift_anchored_depth
from ..m08_surround import MetricBevBuilder,MetricBevConfig
from ..m09_detection.core import Detector,Config,FrameRef
from ..m02_dynamic.core import analyze,Region,Mode
from ..m15_advisory.core import Evidence,Scene,evaluate
from ..m15_advisory.backends import RuleBackend
from .backends import COCO

MOVABLE=frozenset(('person','bicycle','car','motorcycle','bus','train','truck','bird','cat','dog','horse','sheep','cow','elephant','bear','zebra','giraffe'))


def buffer(a,prefix):
    a=np.ascontiguousarray(a);h=hashlib.sha256(a.tobytes()).hexdigest()
    return BufferRef(prefix+'_'+h[:16],a.shape,str(a.dtype),'raw',a.nbytes,h)


def box_regions(detections,shape,padding=5):
    h,w=shape;regions=[]
    for d in detections:
        if d.label not in MOVABLE:continue
        a,b,c,e=d.box;x0=max(0,int(np.floor(a))-padding);x1=min(w,int(np.ceil(c))+padding);y0=max(0,int(np.floor(b))-padding);y1=min(h,int(np.ceil(e))+padding)
        if x1<=x0 or y1<=y0:continue
        m=np.zeros(shape,bool);m[y0:y1,x0:x1]=True;regions.append(Region(m,d.label,'box'))
    return regions


def conservative_mask(detections,shape,*,padding=5):
    """Use M02's class rejection baseline, not a claim that the actor is moving.
    F00 True=exclude; SLAM True=keep. No old masks or ground-truth labels reused.
    """
    return analyze(shape,np.empty((0,2)),np.empty((0,2)),box_regions(detections,shape,padding),mode=Mode.BOX)


def rig_registry(rig):
    cid='multicam_'+hashlib.sha256(json.dumps(vars(rig),sort_keys=True).encode()).hexdigest()[:16]
    cams={n:CalibratedCamera(CameraIntrinsics(n,DistortionModel.NONE,rig.K,(),rig.width,rig.height)) for n in CAMERAS}
    ex=[]
    for n in CAMERAS:
        T=rig.extrinsic(n);ex.append(TransformEstimate('camera_rig',camera_optical_frame(n),rotation_to_quaternion_xyzw(T[:3,:3]),translation_m=T[:3,3]))
    reg=CalibrationRegistry();reg.register(build_calibration_record(rig_id='four_camera_rig',calibration_id=cid,cameras=list(cams.values()),extrinsics=ex,clock_models=(),valid_from_ns=0,source_method='declared_rectified_virtual_rig_unvalidated',report_metadata=vars(rig)))
    return cid,cams,reg


class HybridPipeline:
    def __init__(self,rig=Rig(),*,run_id='hybrid',source='synthetic_analytic',detector_backend=None,relative_depth_backend=None,detector_config=None,strict_detector=False,use_anchored_bev=False,neural_stereo_check=False,mask_padding=5,slam_backend=None,enable_situation=False):
        if source not in ('synthetic_analytic','carla_recorded'):raise ValueError('unsupported source')
        if not 0<=mask_padding<=30:raise ValueError('mask padding')
        self.rig=rig;self.run_id=run_id;self.synthetic=source=='synthetic_analytic';self.source=source
        self.cid,self.cams,self.registry=rig_registry(rig);self.detector_backend=detector_backend;self.relative=relative_depth_backend
        self.strict_detector=bool(strict_detector);self.use_anchored_bev=bool(use_anchored_bev);self.neural_stereo_check=bool(neural_stereo_check);self.mask_padding=mask_padding
        if self.strict_detector and detector_backend is None:raise ValueError('strict semantic mode requires a detector')
        if (use_anchored_bev or neural_stereo_check) and relative_depth_backend is None:raise ValueError('neural depth mode requires a depth backend')
        self.detector=Detector(detector_backend,detector_config or Config(mode='full',full_size=getattr(detector_backend,'input_size',640),confidence=.25)) if detector_backend is not None else None
        self.slam=(slam_backend or MultiCameraSLAM)(rig,max_keyframes=500)
        self.stereo=CpuStereoSgbmDepthBackend(num_disparities=min(64,((rig.width-32)//16)*16))
        self.bev=MetricBevBuilder(BevGridSpec(x_min_m=-30.,x_max_m=30.,y_min_m=-15.,y_max_m=15.,resolution_m=.5,frame_id='camera_rig'),MetricBevConfig(depth_stride=4,ray_march_free_space=False,shared_source_correlation=1.),reference_frame='camera_rig')
        self.health=HealthMonitor('hybrid_perception',[HealthRule('camera_loss',.5,.1,HealthState.DEGRADED,good_samples=2),HealthRule('slam_invalid',.5,.1,HealthState.DEGRADED,good_samples=2),HealthRule('detector_error',.5,.1,HealthState.DEGRADED,good_samples=2),HealthRule('neural_depth_error',.5,.1,HealthState.DEGRADED,good_samples=2)])
        self.last_seq=-1;self.last_stamp=-1;self.start_stamp=None
        self.situation=None
        if enable_situation:
            from ..situation import StereoObjectAdapter
            self.situation=StereoObjectAdapter(rig)
    def _prov(self,producer,backend,keys=(),model_hash=None):
        return Provenance(producer,backend,'0.1.0','hybrid_integration','hybrid_v1',model_hash=model_hash,input_keys=tuple(keys),synthetic=self.synthetic,evaluation_tier=EvaluationTier.SYNTHETIC if self.synthetic else EvaluationTier.EXPERIMENTAL)
    def _env(self,kind,source_id,seq,stamp,frame,prov,payload,status=EnvelopeStatus.VALID,scale=ScaleStatus.NOT_APPLICABLE,metric=MetricValidationStatus.UNKNOWN_SCALE,reasons=()):
        return Envelope(kind,self.run_id,0,source_id,seq,stamp,stamp,'canonical_clock',ClockDomain.RUN_LOCAL_CANONICAL,TimeQuality.SIM,frame,status,scale,metric,prov,payload=payload,calibration_id=self.cid,reason_codes=reasons)
    def _sensor(self,n,seq,stamp,im):
        return self._env(MessageType.SENSOR_FRAME,n,seq,stamp,image_frame(n,'rectified'),self._prov('M05','synchronized_rgb'),SensorFrame(n,'rectified',self.rig.width,self.rig.height,ImageEncoding.BGR8,buffer(im,'rgb')))
    def step(self,seq,stamp,images):
        validate_timestamp_ns(stamp,allow_negative=False)
        if type(seq)!=int or seq<=self.last_seq or stamp<=self.last_stamp:raise ValueError('out of order or duplicate frame')
        if set(images)-set(CAMERAS):raise ValueError('unknown camera')
        for im in images.values():
            if im.dtype!=np.uint8 or im.shape!=(self.rig.height,self.rig.width,3):raise ValueError('invalid rectified BGR frame')
        self.last_seq=seq;self.last_stamp=stamp
        if self.start_stamp is None:self.start_stamp=stamp
        t=time.perf_counter();sensors={n:self._sensor(n,seq,stamp,im) for n,im in images.items()}
        dets={};det_env={};mask_env={};keep={};status={};depth_errors={};detections_error=False;neural_error=False
        for n,im in images.items():
            if self.detector is None:status[n]={'detector':'DISABLED','mask':'UNAVAILABLE'};continue
            try:
                res=self.detector.detect(im,FrameRef(n,str(seq),stamp,self.cid,'canonical_clock','rectified'))
                # Standard COCO label namespace for the known YOLOv8 backend. Fixtures share it.
                d=tuple(d for d in res.detections if d.label in COCO);dets[n]=d
                payload=DetectionSet(sensors[n].key,tuple(Detection2D(f'{n}-{seq}-{j}',COCO.index(x.label),x.label,'coco80',x.box,x.score) for j,x in enumerate(d)),True)
                env=self._env(MessageType.DETECTION_SET,'M09_'+n,seq,stamp,sensors[n].frame_id,self._prov('M09',getattr(self.detector_backend,'name','injected_test_backend'),(sensors[n].key,),getattr(self.detector_backend,'model_hash',None)),payload);det_env[n]=env
                m=conservative_mask(d,im.shape[:2],padding=self.mask_padding);keep[n]=~m.map_exclude_mask
                mask_payload=DynamicMask(sensors[n].key,buffer(m.reject_mask,'exclude'),buffer(m.unknown_mask,'unknown'),'potentially_movable_box_exclusion',float(m.reject_mask.mean()),0,map_exclude_ref=buffer(m.map_exclude_mask,'map_exclude'))
                mask_env[n]=self._env(MessageType.DYNAMIC_MASK,'M02_'+n,seq,stamp,sensors[n].frame_id,self._prov('M02','box_exclusion',(env.key,)),mask_payload)
                status[n]={'detector':'OK','mask':'FRESH','detections':len(d),'excluded_fraction':float(m.reject_mask.mean()),'detector_diagnostics':res.diagnostics}
            except Exception as exc:
                detections_error=True;status[n]={'detector':'FAILED','mask':'UNAVAILABLE','error':type(exc).__name__}
                if self.strict_detector:keep[n]=np.zeros(im.shape[:2],bool)
        t_det=time.perf_counter();stereo={};relative={};anchored={};anchor_status={};chosen={};semantic_keep={n:m.copy() for n,m in keep.items()};consistency={}
        for v in VIEWS:
            l,r=v+'_left',v+'_right'
            if l not in images or r not in images:continue
            if images[l].std()<3 or images[r].std()<3:depth_errors[l]='insufficient_texture';continue
            sd=self.stereo.estimate_stereo(images[l],images[r],self.cams[l],self.rig.baseline_m,run_id=self.run_id,epoch=0,seq=seq,t_capture_ns=stamp,t_measurement_ns=stamp,image_key=sensors[l].key,right_image_key=sensors[r].key,calibration_id=self.cid,source_id='M14_stereo_'+l,synthetic=self.synthetic)
            stereo[l]=sd;chosen[l]=sd
            if self.relative is None:anchor_status[l]={'state':'DISABLED'};continue
            try:
                raw=self.relative.infer(images[l]);rd=build_depth_estimate(raw_values=raw,depth_kind=DepthKind.RELATIVE_INVERSE,run_id=self.run_id,epoch=0,source_id='M14_relative_'+l,seq=seq,t_capture_ns=stamp,t_measurement_ns=stamp,frame_id=self.cams[l].optical_frame_id,image_key=sensors[l].key,provenance=self._prov('M14',getattr(self.relative,'name','injected_test_backend'),(sensors[l].key,),getattr(self.relative,'model_hash',None)),calibration_id=self.cid)
                relative[l]=rd
                # Limit fitting to deterministic spatially distributed measured stereo anchors.
                anchor_sample=np.zeros(rd.shape,bool);anchor_sample[::4,::4]=True
                excluded=~anchor_sample
                if l in semantic_keep:excluded |= ~semantic_keep[l]
                # Exclude right-camera movable support at the correspondence location too.
                if r in semantic_keep:
                    disparity=np.divide(self.rig.K[0,0]*self.rig.baseline_m,sd.values,out=np.zeros(sd.shape),where=sd.valid_mask)
                    x=np.rint(np.arange(self.rig.width)[None,:]-disparity).astype(int);y=np.arange(self.rig.height)[:,None]
                    excluded |= (x<0)|(x>=self.rig.width)|~semantic_keep[r][y,np.clip(x,0,self.rig.width-1)]
                fit=estimate_scale_shift_anchored_depth(rd,sd,exclude_mask=excluded,max_skew_ns=0)
                anchor_status[l]={'state':'ACCEPTED' if fit.ok else 'REJECTED','detail':fit.detail,'inlier_fraction':fit.inlier_fraction,'holdout_median_rel_err':fit.holdout_median_rel_err,'holdout_p90_rel_err':fit.holdout_p90_rel_err}
                if fit.ok:
                    ad=replace(fit.depth_estimate,envelope=replace(fit.depth_estimate.envelope,source_id='M14_anchored_'+l));anchored[l]=ad
                    if self.use_anchored_bev:chosen[l]=ad  # separate experimental ablation, NOT independent fusion
                    if self.neural_stereo_check:
                        # Disagreement rejects a landmark only. Never convert neural depth into fake right-camera pixels.
                        both=sd.valid_mask&ad.valid_mask;bad=both&(np.abs(sd.values-ad.values)>np.maximum(.5,.2*sd.values));keep[l]=keep.get(l,np.ones(sd.shape,bool))&~bad;consistency[l]=float(bad.mean())
            except Exception as exc:
                neural_error=True;anchor_status[l]={'state':'FAILED','error':type(exc).__name__}
        t_depth=time.perf_counter();est=self.slam.step(seq,stamp,images,keep);t_slam=time.perf_counter()
        pose_payload=est.to_f00_transform();pose=self._env(MessageType.TRANSFORM_ESTIMATE,'M01_multicam_slam',seq,stamp,'map',self._prov('M01','stereo_multicam_slam',tuple(x.key for x in sensors.values())+tuple(x.key for x in mask_env.values())+tuple(x.envelope.key for x in anchored.values() if self.neural_stereo_check)),pose_payload,EnvelopeStatus.VALID if pose_payload is not None else EnvelopeStatus.INVALID,ScaleStatus.METRIC if pose_payload is not None else ScaleStatus.UNSCALED,MetricValidationStatus.METRIC_UNVALIDATED if pose_payload is not None else MetricValidationStatus.INVALID_OBSERVATION,() if pose_payload is not None else (ReasonCode.NO_EVIDENCE,))
        bev=None
        if pose_payload is not None:
            bev=self.bev.build(self.registry,self.cid,[v+'_left' for v in VIEWS],chosen,run_id=self.run_id,epoch=0,seq=seq,reference_time_ns=stamp,reference_pose_key=pose.key)
            bev=replace(bev,envelope=replace(bev.envelope,provenance=replace(bev.envelope.provenance,synthetic=self.synthetic,evaluation_tier=EvaluationTier.SYNTHETIC if self.synthetic else EvaluationTier.EXPERIMENTAL)))
        t_bev=time.perf_counter()
        hr=self.health.observe({'camera_loss':float(len(images)<4),'slam_invalid':float(pose_payload is None),'detector_error':float(detections_error),'neural_depth_error':float(neural_error)},time.monotonic_ns(),good_key=pose.key if pose_payload is not None else None)
        # M15 rule advisory consumes only same-frame detection evidence, never authority.
        event_s=(stamp-self.start_stamp)/1e9;evidence=[]
        for n,ds in dets.items():
            for i,d in enumerate(ds):
                code='pedestrian_present' if d.label=='person' else 'vehicle_present' if d.label in ('car','truck','bus','motorcycle','bicycle') else None
                if code:evidence.append(Evidence(f'{n}-{seq}-{i}',code,f'M09-{n}',event_s,event_s,float(d.score)))
        rule=evaluate(Scene('epoch0',f'frame-{seq}','canonical_clock',event_s,event_s,'normal' if hr.state==HealthState.OK and not detections_error and self.detector is not None else 'degraded',tuple(evidence[:128])),RuleBackend())
        # Covariance-free pose cannot support trustworthy global tracks or collision probabilities.
        summary={'seq':seq,'stamp_ns':str(stamp),'source':self.source,'calibration_id':self.cid,'cameras':sorted(images),'detection_status':status,'anchor_status':anchor_status,'depth_errors':depth_errors,'neural_landmark_rejection_fraction':consistency,'slam_state':est.state,'pose':None if est.T_map_base is None else est.T_map_base.tolist(),'pose_envelope':pose.to_dict(),'slam_diagnostics':est.diagnostics,'depth_valid_fraction':{n:float(d.valid_mask.mean()) for n,d in stereo.items()},'depth_envelopes':{n:d.envelope.to_dict() for n,d in chosen.items()},'relative_depth_envelopes':{n:d.envelope.to_dict() for n,d in relative.items()},'anchored_depth_envelopes':{n:d.envelope.to_dict() for n,d in anchored.items()},'detection_envelopes':{n:e.to_dict() for n,e in det_env.items()},'dynamic_mask_envelopes':{n:e.to_dict() for n,e in mask_env.items()},'sensor_envelopes':{n:e.to_dict() for n,e in sensors.items()},'bev_envelope':None if bev is None else bev.envelope.to_dict(),'bev_unknown_fraction':None if bev is None else float(bev.unknown_mask.mean()),'bev_invariant_violations':0 if bev is None else int(np.count_nonzero(bev.cell_state[bev.unknown_mask]!=0)),'health':hr.to_dict(),'advisory':{'backend':rule.backend,'reason':rule.reason,'advisories':[asdict(a) for a in rule.advisories],'authority':'NONE'},'risk':{'status':'UNAVAILABLE','reason':'no calibrated joint ego/object covariance or integrated metric 3D tracks'},'timing_ms':{'detection':(t_det-t)*1000,'depth':(t_depth-t_det)*1000,'slam':(t_slam-t_depth)*1000,'bev':(t_bev-t_slam)*1000,'total':(time.perf_counter()-t)*1000}}
        products={'stereo':stereo,'relative':relative,'anchored':anchored,'selected':chosen,'keep':keep,'detections':dets,'bev':bev}
        if self.situation is not None:summary['situation']=self.situation.step(summary,products)
        return summary,products
