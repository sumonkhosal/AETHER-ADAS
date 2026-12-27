"""Run observation-only perception; evaluator reads truth only after estimates are saved."""
from pathlib import Path
import time, json, hashlib, csv, platform
import cv2
import numpy as np
from ...core import (Envelope, MessageType, MessageKey, ClockDomain, TimeQuality, EnvelopeStatus,
    ScaleStatus, MetricValidationStatus, Provenance, EvaluationTier, SensorFrame, BufferRef, ImageEncoding,
    image_frame, EgoState, TransformEstimate, HealthState, rotation_to_quaternion_xyzw, FRAME_ODOM, FRAME_BASE_LINK,
    BevGridSpec, se3_inv)
from ..m14_depth import CpuStereoSgbmDepthBackend
from ..m08_surround import MetricBevBuilder, MetricBevConfig
from ..m01_localization.stereo_vo import StereoVO
from .recording import Recording,write_json

class Pipeline:
    def __init__(self,rig,run_id,depth_stride=4,num_disparities=48):
        self.rig=rig; self.run_id=run_id; self.cam,self.reg=rig.registry(); self.vo=StereoVO(rig.K,rig.T_base_cam('left'))
        self.depth=CpuStereoSgbmDepthBackend(num_disparities=num_disparities,block_size=5)
        self.bev=MetricBevBuilder(BevGridSpec(x_min_m=0.,x_max_m=30.,y_min_m=-12.,y_max_m=12.,resolution_m=.5),MetricBevConfig(depth_stride=depth_stride,ray_march_free_space=False))
        self.last_seq=-1; self.last_stamp=-1
    def _sensor(self,obs,side):
        im=getattr(obs,side); key=obs.key(self.run_id,side)
        return Envelope(MessageType.SENSOR_FRAME,self.run_id,0,side,obs.seq,obs.stamp_ns,obs.stamp_ns,'canonical_clock',ClockDomain.RUN_LOCAL_CANONICAL,TimeQuality.SIM,image_frame(side,'native'),EnvelopeStatus.VALID,ScaleStatus.NOT_APPLICABLE,MetricValidationStatus.UNKNOWN_SCALE,Provenance('M05','rectified_stereo_recording','0.1.0','pilot','rig_'+self.rig.calibration_id,synthetic=True,evaluation_tier=EvaluationTier.SYNTHETIC),payload=SensorFrame(side,'native',self.rig.width,self.rig.height,ImageEncoding.BGR8,BufferRef(f'{side}_{obs.seq}',im.shape,str(im.dtype),'raw',im.nbytes,hashlib.sha256(im.tobytes()).hexdigest())),calibration_id=self.rig.calibration_id)
    def step(self,obs):
        if obs is None:
            self.vo.missing(); return {'status':'missing','vo':{'state':'LOST','reason':'missing_observation'},'timing_ms':{}},None,None,None
        if obs.seq<=self.last_seq or obs.stamp_ns<=self.last_stamp: raise ValueError('out of order observation')
        self.last_seq=obs.seq; self.last_stamp=obs.stamp_ns
        t=time.perf_counter_ns(); left=self._sensor(obs,'left'); right=self._sensor(obs,'right')
        d=self.depth.estimate_stereo(obs.left,obs.right,self.cam,self.rig.baseline_m,run_id=self.run_id,epoch=0,seq=obs.seq,t_capture_ns=obs.stamp_ns,t_measurement_ns=obs.stamp_ns,image_key=left.key,right_image_key=right.key,calibration_id=self.rig.calibration_id)
        t1=time.perf_counter_ns(); T,vo=self.vo.step(obs.left,d.values,d.valid_mask); t2=time.perf_counter_ns()
        pose=None; b=None
        if T is not None:
            state=HealthState.INIT if vo['state']=='INIT' else HealthState.OK
            pose=Envelope(MessageType.EGO_STATE,self.run_id,0,'M01_stereo_vo_pilot',obs.seq,obs.stamp_ns,obs.stamp_ns,'canonical_clock',ClockDomain.RUN_LOCAL_CANONICAL,TimeQuality.SIM,FRAME_ODOM,EnvelopeStatus.VALID,ScaleStatus.METRIC,MetricValidationStatus.METRIC_UNVALIDATED,Provenance('M01','stereo_lk_pnp','0.1.0','pilot','pilot_v1',input_keys=(left.key,right.key,d.envelope.key),synthetic=True,evaluation_tier=EvaluationTier.SYNTHETIC),payload=EgoState(TransformEstimate(FRAME_ODOM,FRAME_BASE_LINK,rotation_to_quaternion_xyzw(T[:3,:3]),translation_m=T[:3,3]),state,left.key),calibration_id=self.rig.calibration_id)
            b=self.bev.build(self.reg,self.rig.calibration_id,['left'],{'left':d},run_id=self.run_id,epoch=0,seq=obs.seq,reference_time_ns=obs.stamp_ns,reference_pose_key=pose.key)
        t3=time.perf_counter_ns()
        return {'status':'processed','vo':vo,'depth_status':d.envelope.status.value,'metric_validation':d.envelope.metric_validation_status.value,'depth_valid_fraction':float(d.valid_mask.mean()),'bev_status':None if b is None else b.envelope.status.value,'bev_unknown_fraction':None if b is None else float(b.unknown_mask.mean()),'timing_ms':{'stereo':(t1-t)/1e6,'vo':(t2-t1)/1e6,'bev':(t3-t2)/1e6,'total':(t3-t)/1e6},'sensor_keys':[left.key.to_dict(),right.key.to_dict()],'depth_envelope':d.envelope.to_dict(),'pose_envelope':None if pose is None else pose.to_dict(),'bev_envelope':None if b is None else b.envelope.to_dict()},d,b,T


def run(record_path,out,depth_stride=4,num_disparities=48):
    rec=Recording(record_path); out=Path(out); out.mkdir(parents=True,exist_ok=False); (out/'predictions').mkdir(); (out/'preview').mkdir()
    cv2.setNumThreads(1); cv2.setRNGSeed(123)
    pipeline=Pipeline(rec.rig,rec.meta['run_id'],depth_stride,num_disparities); rows=[]
    for i,f in enumerate(rec.frames):
        obs=rec.observation(i); r,d,b,T=pipeline.step(obs); seq=f['seq']; r.update(seq=seq,stamp_ns=f['stamp_ns']); rows.append(r)
        if d is not None:
            arrays={'depth':d.values,'mask':d.valid_mask}
            if T is not None: arrays['T_odom_base']=T
            if b is not None: arrays['bev_state']=b.cell_state; arrays['bev_unknown']=b.unknown_mask
            np.savez_compressed(out/'predictions'/f'{seq:08d}.npz',**arrays)
            dm=cv2.applyColorMap(np.uint8(np.clip(d.values/30,0,1)*255),cv2.COLORMAP_TURBO); dm[~d.valid_mask]=0
            cv2.imwrite(str(out/'preview'/f'{seq:08d}_rgb.jpg'),obs.left); cv2.imwrite(str(out/'preview'/f'{seq:08d}_depth.jpg'),dm)
            if b is not None:
                colors=np.array([[45,45,45],[100,130,100],[50,80,240]],np.uint8); im=colors[b.cell_state]; im=cv2.resize(im,None,fx=5,fy=5,interpolation=cv2.INTER_NEAREST); cv2.imwrite(str(out/'preview'/f'{seq:08d}_bev.jpg'),im)
    write_json(out/'frames.json',rows)
    metrics=evaluate(rec,out,rows); write_json(out/'metrics.json',metrics)
    return metrics


def evaluate(rec,out,rows):
    """Independent evaluator. All expected frames count in coverage; no truth supplied to Pipeline."""
    from ...benchmarks.trajectory import PoseSample,evaluate_trajectory
    est=[]; gt=[]; all_pixels=0; matched_pixels=0; absrel_sum=0.; sq_sum=0.; bev_frames=0; violations=0; rows_flat=[]; origin=None
    for i,(f,r) in enumerate(zip(rec.frames,rows)):
        truth=rec.truth(i); seq=f['seq']; stamp=int(f['stamp_ns']); p=out/'predictions'/f'{seq:08d}.npz'; arr={}
        if p.exists():
            with np.load(p,allow_pickle=False) as d: arr={k:d[k] for k in d.files}
        if truth is not None and 'axial_depth_m' in truth:
            z=truth['axial_depth_m']; valid=np.isfinite(z)&(z>=.2)&(z<=80); all_pixels+=int(valid.sum());
            if 'depth' in arr:
                ok=valid&arr['mask']; n=int(ok.sum()); matched_pixels+=n; err=arr['depth'][ok]-z[ok]; absrel_sum+=float(np.sum(np.abs(err)/z[ok])); sq_sum+=float(err@err)
        if truth is not None and 'T_world_base' in truth:
            if origin is None: origin=se3_inv(truth['T_world_base'])
            gt.append(PoseSample(stamp,origin@truth['T_world_base'],True)); est.append(PoseSample(stamp,arr.get('T_odom_base'), 'T_odom_base' in arr))
        if 'bev_state' in arr and r['bev_status']=='VALID':
            bev_frames+=1; violations+=int(np.count_nonzero(arr['bev_state'][arr['bev_unknown']]!=0))
        rows_flat.append({'seq':seq,'stamp_ns':f['stamp_ns'],'status':r['status'],'vo_state':r['vo']['state'],'depth_valid_fraction':r.get('depth_valid_fraction'),'bev_status':r.get('bev_status'),**r['timing_ms']})
    with (out/'metrics_frames.csv').open('w',newline='',encoding='utf-8') as fp:
        cols=list(dict.fromkeys(k for row in rows_flat for k in row)); w=csv.DictWriter(fp,fieldnames=cols); w.writeheader(); w.writerows(rows_flat)
    lat=[r['timing_ms']['total'] for r in rows if 'total' in r['timing_ms']]; stage={k:float(np.percentile([r['timing_ms'][k] for r in rows if k in r['timing_ms']],95)) for k in ('stereo','vo','bev','total') if lat}
    traj_result=evaluate_trajectory(est,gt,max_diff_ns=0,allow_sim3=False) if gt else None
    traj=traj_result.to_flat_metrics() if traj_result else None
    if traj is not None: traj["warnings"]=list(traj_result.warnings)
    return {'source':rec.meta['source'],'run_id':rec.meta['run_id'],'evidence':'E1_synthetic' if rec.meta['source']=='synthetic_analytic' else 'carla_recorded_unvalidated','recording_complete':rec.meta['complete'],'scientifically_validated_real_world':False,'frames_expected':len(rows),'frames_processed':sum(r['status']=='processed' for r in rows),'depth_coverage':matched_pixels/all_pixels if all_pixels else None,'depth_absrel':absrel_sum/matched_pixels if matched_pixels else None,'depth_rmse_m':float(np.sqrt(sq_sum/matched_pixels)) if matched_pixels else None,'depth_reference_pixels':all_pixels,'depth_matched_pixels':matched_pixels,'bev_valid_frames':bev_frames,'bev_unknown_invariant_violations':violations,'trajectory':traj,'latency_p95_ms':stage,'environment':{'python':platform.python_version(),'opencv':cv2.__version__,'numpy':np.__version__,'platform':platform.platform()},'unavailable_modules':['M02 dynamic filtering','M03 loop closure','M04 prediction','M06 risk','M09 detection','M10 full health','M11 recovery','M12 safety supervision','M13 sensor fusion','M15 VLM','M17 object fusion'],'bev_accuracy':'not evaluated: no independent occupancy labels'}
