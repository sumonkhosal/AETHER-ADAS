"""Local-only model adapters. No implicit downloads or legacy pickle deserialization.
Native DAV2 Small checkpoint from the original repository is supported with weights_only.
YOLOv8 COCO ONNX (standard non-NMS raw detect export) is supported via OpenCV DNN.
"""
from pathlib import Path
import sys
import cv2
import numpy as np
from ...core.model_registry import ModelRecord, ModelRegistry, ModelFormat, ModelValidationStatus
from ..m09_detection.core import Raw

COCO = tuple('person,bicycle,car,motorcycle,airplane,bus,train,truck,boat,traffic light,fire hydrant,stop sign,parking meter,bench,bird,cat,dog,horse,sheep,cow,elephant,bear,zebra,giraffe,backpack,umbrella,handbag,tie,suitcase,frisbee,skis,snowboard,sports ball,kite,baseball bat,baseball glove,skateboard,surfboard,tennis racket,bottle,wine glass,cup,fork,knife,spoon,bowl,banana,apple,sandwich,orange,broccoli,carrot,hot dog,pizza,donut,cake,chair,couch,potted plant,bed,dining table,toilet,tv,laptop,mouse,remote,keyboard,cell phone,microwave,oven,toaster,sink,refrigerator,book,clock,vase,scissors,teddy bear,hair drier,toothbrush'.split(','))


def approved_artifact(path, sha256, *, model_id, fmt, source, license_name, approved):
    p=Path(path).resolve()
    r=ModelRegistry(allowed_root=p.parent)
    r.register(ModelRecord(model_id=model_id,version='owner-supplied-local',backend=model_id,source=source,license=license_name,sha256=sha256,expected_format=fmt,capabilities=('inference',),min_ram_mb=1024,min_vram_mb=0,requires_gpu=False,validation_status=ModelValidationStatus.UNVALIDATED,approved=approved,local_relative_path=p.name))
    r.require_verified_load(model_id,p)
    return p


class DepthAnythingSmall:
    name='depth_anything_v2_small_relative'
    def __init__(self,path,sha256,*,vendor_dir,approved=False,device='cpu',input_size=224):
        p=approved_artifact(path,sha256,model_id=self.name,fmt=ModelFormat.PYTORCH_STATE_DICT_WEIGHTS_ONLY,source='local original AETHER model artifact; upstream identity not independently verified',license_name='owner review required; upstream Small Apache-2.0',approved=approved)
        if input_size<112 or input_size%14 or input_size>518: raise ValueError('input size must be a multiple of 14 between 112 and 518')
        import torch
        if device!='cpu' and not (device=='cuda' and torch.cuda.is_available()):raise ValueError('device unavailable')
        vendor=Path(vendor_dir).resolve()
        if not (vendor/'depth_anything_v2'/'dpt.py').is_file():raise FileNotFoundError(vendor)
        # Import checked-in code, not a downloaded model implementation.
        sys.path.insert(0,str(vendor))
        try:
            from depth_anything_v2.dpt import DepthAnythingV2
            from depth_anything_v2.util.transform import Resize,NormalizeImage,PrepareForNet
        finally:sys.path.pop(0)
        self.torch=torch; self.device=device; self.model_hash=sha256.lower();self.input_size=input_size
        self.transforms=(Resize(width=input_size,height=input_size,resize_target=False,keep_aspect_ratio=True,ensure_multiple_of=14,resize_method='lower_bound',image_interpolation_method=cv2.INTER_CUBIC),NormalizeImage(mean=[.485,.456,.406],std=[.229,.224,.225]),PrepareForNet())
        model=DepthAnythingV2(encoder='vits',features=64,out_channels=[48,96,192,384])
        state=torch.load(p,map_location='cpu',weights_only=True)
        model.load_state_dict(state,strict=True);self.model=model.to(device).eval()
    def infer(self,image):
        if image.dtype!=np.uint8 or image.ndim!=3 or image.shape[2]!=3:raise ValueError('BGR uint8 input required')
        a={'image':cv2.cvtColor(image,cv2.COLOR_BGR2RGB)/255.}
        for f in self.transforms:a=f(a)
        x=self.torch.from_numpy(a['image']).unsqueeze(0).to(self.device,dtype=self.torch.float32)
        with self.torch.inference_mode():
            d=self.model(x)
            d=self.torch.nn.functional.interpolate(d[:,None],image.shape[:2],mode='bilinear',align_corners=True)[0,0].cpu().numpy()
        if d.shape!=image.shape[:2] or not np.isfinite(d).all():raise ValueError('invalid depth output')
        return d


def letterbox(image,size):
    h,w=image.shape[:2];s=min(size/w,size/h);nw,nh=round(w*s),round(h*s)
    x=(size-nw)//2;y=(size-nh)//2
    canvas=np.full((size,size,3),114,np.uint8);canvas[y:y+nh,x:x+nw]=cv2.resize(image,(nw,nh),interpolation=cv2.INTER_LINEAR)
    return canvas,(nw/w,nh/h,x,y)


def decode_yolov8(raw,transform,shape,confidence,*,max_candidates=1000):
    """Standard YOLOv8 COCO detect export: [1,84,N] xywh + 80 class probabilities.
    No objectness channel; no mask/pose/end-to-end NMS formats accepted.
    M09 performs class-aware NMS and tile merge in original pixel coordinates.
    """
    a=np.asarray(raw)
    if a.ndim!=3 or a.shape[0]!=1 or a.shape[1]!=84:raise ValueError(f'expected raw YOLOv8 COCO [1,84,N], got {a.shape}')
    a=a[0].T
    if not np.isfinite(a).all() or np.any((a[:,4:]<0)|(a[:,4:]>1)):raise ValueError('invalid YOLO output')
    cls=np.argmax(a[:,4:],axis=1);scores=a[np.arange(len(a)),4+cls];ids=np.flatnonzero(scores>=confidence)
    ids=ids[np.argsort(-scores[ids],kind='stable')[:max_candidates]]
    sx,sy,px,py=transform;h,w=shape
    out=[]
    for i in ids:
        cx,cy,bw,bh=a[i,:4]
        if bw<=0 or bh<=0:continue
        box=(max(0.,(cx-bw/2-px)/sx),max(0.,(cy-bh/2-py)/sy),min(float(w),(cx+bw/2-px)/sx),min(float(h),(cy+bh/2-py)/sy))
        if box[2]>box[0] and box[3]>box[1]:out.append(Raw(tuple(map(float,box)),COCO[int(cls[i])],float(scores[i])))
    return out


class YoloV8Onnx:
    name='yolov8_coco_onnx'
    def __init__(self,path,sha256,*,approved=False,input_size=640):
        p=approved_artifact(path,sha256,model_id=self.name,fmt=ModelFormat.ONNX,source='owner-exported local YOLOv8 COCO detect ONNX',license_name='owner review required; Ultralytics AGPL/commercial terms',approved=approved)
        if input_size<32 or input_size%32:raise ValueError('invalid YOLO input size')
        self.input_size=input_size;self.model_hash=sha256.lower();self.net=cv2.dnn.readNetFromONNX(str(p));self.net.setPreferableBackend(cv2.dnn.DNN_BACKEND_OPENCV);self.net.setPreferableTarget(cv2.dnn.DNN_TARGET_CPU)
    def predict(self,images,size,confidence):
        if size!=self.input_size:raise ValueError('M09 inference size must match static ONNX input')
        out=[]
        for im in images:
            a,tr=letterbox(im,size);self.net.setInput(cv2.dnn.blobFromImage(a,1/255.,(size,size),swapRB=True,crop=False));out.append(decode_yolov8(self.net.forward(),tr,im.shape[:2],confidence))
        return out


class YoloV8Native:
    """Tensor-only inference runtime for the known bundled YOLOv8n COCO weights.
    The fixed graph is independent of Ultralytics; parity with their runtime is pending.
    """
    name='yolov8n_coco_native_tensor_only'
    def __init__(self,path,sha256,*,approved=False,input_size=320,device='cpu'):
        p=approved_artifact(path,sha256,model_id=self.name,fmt=ModelFormat.SAFETENSORS,source='tensor-only conversion of owner-supplied early YOLOv8n checkpoint',license_name='original checkpoint license terms apply; owner review required',approved=approved)
        if input_size<160 or input_size%32 or input_size>960:raise ValueError('invalid YOLO input size')
        import torch
        from safetensors.torch import load_file
        from .yolov8_native import FixedYoloV8n
        if device!='cpu' and not (device=='cuda' and torch.cuda.is_available()):raise ValueError('device unavailable')
        self.torch=torch;self.device=device;self.input_size=input_size;self.model_hash=sha256.lower();self.model=FixedYoloV8n();self.model.load_state_dict(load_file(str(p),device='cpu'),strict=True);self.model.to(device).eval()
    def predict(self,images,size,confidence):
        if size<160 or size%32 or size>960:raise ValueError('invalid inference size')
        prepared=[letterbox(im,size) for im in images];batch=np.stack([cv2.cvtColor(a,cv2.COLOR_BGR2RGB).transpose(2,0,1) for a,tr in prepared]);x=self.torch.from_numpy(batch).to(self.device,dtype=self.torch.float32)/255.
        with self.torch.inference_mode():out=self.model(x).cpu().numpy()
        return [decode_yolov8(out[i:i+1],tr,im.shape[:2],confidence) for i,(im,(_,tr)) in enumerate(zip(images,prepared))]
