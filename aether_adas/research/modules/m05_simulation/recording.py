"""Versioned, bounded, lossless stereo recording. Observations and truth are separate."""
from dataclasses import dataclass
from pathlib import Path
import hashlib, json
import cv2
import numpy as np
from ...core import (CameraIntrinsics, DistortionModel, R_BASE_CAM_IDEAL, FRAME_BASE_LINK,
    camera_optical_frame, rotation_to_quaternion_xyzw, TransformEstimate, se3_from_rt,
    MessageKey, MessageType, validate_timestamp_ns)
from ..m07_calibration import CalibratedCamera, CalibrationRegistry, build_calibration_record

@dataclass(frozen=True)
class Rig:
    width: int = 320
    height: int = 192
    focal_px: float = 240.0
    baseline_m: float = 0.5
    mount_x_m: float = 1.0
    mount_z_m: float = 1.6
    def __post_init__(self):
        if type(self.width) is not int or type(self.height) is not int or not (128 <= self.width <= 1920 and 64 <= self.height <= 1080):
            raise ValueError('unsupported image size')
        vals=(self.focal_px,self.baseline_m,self.mount_x_m,self.mount_z_m)
        if not np.all(np.isfinite(vals)) or self.focal_px<=0 or self.baseline_m<=0 or self.mount_z_m<=0:
            raise ValueError('invalid stereo rig')
    @property
    def K(self):
        return np.array([[self.focal_px,0,(self.width-1)/2],[0,self.focal_px,(self.height-1)/2],[0,0,1.]],float)
    def T_base_cam(self, side):
        if side not in ('left','right'): raise ValueError('invalid side')
        return se3_from_rt(R_BASE_CAM_IDEAL,np.array([self.mount_x_m, self.baseline_m/2*(1 if side=='left' else -1),self.mount_z_m]))
    @property
    def calibration_id(self):
        return 'stereo_'+hashlib.sha256(json.dumps(vars(self),sort_keys=True).encode()).hexdigest()[:16]
    def registry(self):
        cams=[CalibratedCamera(CameraIntrinsics(s,DistortionModel.NONE,self.K,(),self.width,self.height)) for s in ('left','right')]
        exts=[TransformEstimate(FRAME_BASE_LINK,camera_optical_frame(s),rotation_to_quaternion_xyzw(self.T_base_cam(s)[:3,:3]),translation_m=self.T_base_cam(s)[:3,3]) for s in ('left','right')]
        reg=CalibrationRegistry(); reg.register(build_calibration_record(rig_id='rectified_virtual_stereo',calibration_id=self.calibration_id,cameras=cams,extrinsics=exts,clock_models=(),valid_from_ns=0,source_method='declared_virtual_rig_unvalidated',report_metadata=vars(self)))
        return cams[0],reg

@dataclass(frozen=True)
class Observation:
    seq: int
    stamp_ns: int
    left: np.ndarray
    right: np.ndarray
    def __post_init__(self):
        if type(self.seq) is not int or self.seq<0: raise ValueError('invalid sequence')
        validate_timestamp_ns(self.stamp_ns,allow_negative=False)
        for im in (self.left,self.right):
            if im.ndim!=3 or im.shape[2]!=3 or im.dtype!=np.uint8: raise ValueError('BGR uint8 required')
        if self.left.shape!=self.right.shape: raise ValueError('stereo shape mismatch')
    def key(self, run_id, side):
        return MessageKey(run_id,0,side,MessageType.SENSOR_FRAME,self.seq)


def write_json(path, data):
    path=Path(path); tmp=path.with_suffix(path.suffix+'.tmp'); tmp.write_text(json.dumps(data,indent=2,allow_nan=False),encoding='utf-8'); tmp.replace(path)

class Recording:
    def __init__(self, path):
        self.path=Path(path); self.meta=json.loads((self.path/'manifest.json').read_text(encoding='utf-8'))
        if self.meta['schema']!='aether.stereo.v1' or self.meta['source'] not in ('synthetic_analytic','carla_recorded'):
            raise ValueError('unknown recording schema/source')
        self.rig=Rig(**self.meta['rig']); self.frames=self.meta['frames']
        if not isinstance(self.frames,list) or len(self.frames)>100000: raise ValueError('invalid frame count')
        prev_seq=-1; prev_t=-1
        for f in self.frames:
            seq=f['seq']; t=int(f['stamp_ns']); validate_timestamp_ns(t,allow_negative=False)
            if type(seq) is not int or seq<=prev_seq or t<=prev_t or type(f['available']) is not bool: raise ValueError('nonmonotonic recording')
            prev_seq,prev_t=seq,t
    def observation(self,index):
        f=self.frames[index]; seq=f['seq']
        if not f['available']: return None
        ims=[cv2.imread(str(self.path/'observations'/f'{seq:08d}_{s}.png'),cv2.IMREAD_COLOR) for s in ('left','right')]
        if any(im is None or im.shape!=(self.rig.height,self.rig.width,3) for im in ims): raise ValueError(f'corrupt/missing image at {seq}')
        return Observation(seq,int(f['stamp_ns']),*ims)
    def truth(self,index):
        f=self.frames[index]; p=self.path/'ground_truth'/f"{f['seq']:08d}.npz"
        if not p.exists(): return None
        with np.load(p,allow_pickle=False) as d:
            return {k:d[k] for k in d.files}

class Writer:
    def __init__(self,path,rig,source,run_id,metadata=None):
        self.path=Path(path); self.path.mkdir(parents=True,exist_ok=False)
        (self.path/'observations').mkdir(); (self.path/'ground_truth').mkdir()
        self.rig=rig; self.meta={'schema':'aether.stereo.v1','source':source,'run_id':run_id,'rig':vars(rig),'frames':[],'metadata':metadata or {},'complete':False}
        self.flush()
    def flush(self): write_json(self.path/'manifest.json',self.meta)
    def append(self,seq,stamp_ns,observation=None,truth=None,reason=None):
        if self.meta['frames'] and (seq<=self.meta['frames'][-1]['seq'] or stamp_ns<=int(self.meta['frames'][-1]['stamp_ns'])): raise ValueError('nonmonotonic append')
        validate_timestamp_ns(stamp_ns,allow_negative=False)
        if observation is not None:
            if observation.seq!=seq or observation.stamp_ns!=stamp_ns: raise ValueError('observation key mismatch')
            for s,im in [('left',observation.left),('right',observation.right)]:
                if im.shape!=(self.rig.height,self.rig.width,3) or not cv2.imwrite(str(self.path/'observations'/f'{seq:08d}_{s}.png'),im): raise IOError('image write failed')
        if truth is not None: np.savez_compressed(self.path/'ground_truth'/f'{seq:08d}.npz',**truth)
        self.meta['frames'].append({'seq':seq,'stamp_ns':str(stamp_ns),'available':observation is not None,'reason':reason}); self.flush()
    def finish(self): self.meta['complete']=True; self.flush()
