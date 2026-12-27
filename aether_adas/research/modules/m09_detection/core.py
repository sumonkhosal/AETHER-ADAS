"""Experimental 2-D detector. No world frame or clock convention is introduced."""
from dataclasses import dataclass
from typing import Protocol, Sequence, Any, Callable
import logging, math, time
import numpy as np

Box = tuple[float, float, float, float]
log = logging.getLogger(__name__)

@dataclass(frozen=True)
class FrameRef:
    camera_id: str
    frame_id: str
    timestamp: Any  # opaque master timestamp, unchanged
    calibration_id: str | None = None
    clock_id: str | None = None
    image_space: str = 'native'  # caller must identify raw/rectified space in master adapter
    def __post_init__(self):
        if not self.camera_id or not self.frame_id or self.timestamp is None:
            raise ValueError('camera, frame and timestamp required')

@dataclass(frozen=True)
class Raw:
    box: Box
    label: str
    score: float

@dataclass(frozen=True)
class Detection:
    box: Box
    label: str
    score: float
    frame: FrameRef
    sources: tuple[str, ...]
    partial: bool = False  # touches internal crop boundary, not actual occlusion

@dataclass(frozen=True)
class Config:
    mode: str = 'hybrid'
    tile: int = 640
    overlap: float = .25
    full_size: int = 960
    tile_size: int = 640
    batch: int = 4
    confidence: float = .10
    iou: float = .5
    merge: str = 'nms'
    full_scales: tuple[int, ...] = ()
    edge_margin: float = 2.
    max_tiles: int = 128
    def __post_init__(self):
        if self.mode not in ('full','tiled','hybrid') or self.merge not in ('nms','weighted'):
            raise ValueError('invalid mode/merge')
        if self.tile < 1 or self.batch < 1 or self.max_tiles < 1 or not 0 <= self.overlap < 1:
            raise ValueError('invalid tile parameters')
        if any(s < 32 or s % 32 for s in (self.full_size,self.tile_size,*self.full_scales)):
            raise ValueError('network sizes must be positive multiples of 32')
        if not 0 <= self.confidence <= 1 or not 0 < self.iou <= 1 or self.edge_margin < 0 or not math.isfinite(self.edge_margin):
            raise ValueError('invalid thresholds')

class Backend(Protocol):
    def predict(self, images: Sequence[np.ndarray], size: int, confidence: float) -> Sequence[Sequence[Raw]]:
        """Return xyxy pixels in each supplied crop, AFTER undoing any letterbox."""
        ...

def starts(length: int, tile: int, overlap: float):
    if length <= tile: return [0]
    step = max(1, int(tile * (1-overlap)))
    last = length-tile
    return list(range(0,last,step)) + [last]

def tiles(w: int,h: int,cfg: Config):
    # Check count before allocation, including edge-aligned last tile.
    step=max(1,int(cfg.tile*(1-cfg.overlap)))
    nx=1+math.ceil(max(0,w-cfg.tile)/step); ny=1+math.ceil(max(0,h-cfg.tile)/step)
    if nx*ny > cfg.max_tiles: raise ValueError('tile budget exceeded; adjust tile/overlap explicitly')
    return [(x,y,min(w,x+cfg.tile),min(h,y+cfg.tile)) for y in starts(h,cfg.tile,cfg.overlap) for x in starts(w,cfg.tile,cfg.overlap)]

def iou(a: Box,b: Box):
    inter=max(0,min(a[2],b[2])-max(a[0],b[0]))*max(0,min(a[3],b[3])-max(a[1],b[1]))
    union=(a[2]-a[0])*(a[3]-a[1])+(b[2]-b[0])*(b[3]-b[1])-inter
    return inter/union if union>0 else 0.

def merge_boxes(dets: Sequence[Detection], threshold: float, method: str):
    # Greedy class-aware seed clustering; never compare independent observations.
    if method not in ('nms','weighted') or not 0 < threshold <= 1:
        raise ValueError('invalid merge configuration')
    if dets and any(d.frame != dets[0].frame for d in dets):
        raise ValueError('cannot merge different camera/frame metadata')
    pending=sorted(dets,key=lambda d:(-d.score,d.partial,d.label,d.box,d.sources)); out=[]
    while pending:
        seed=pending.pop(0); group=[seed]; rest=[]
        for d in pending:
            (group if d.label==seed.label and iou(seed.box,d.box)>=threshold else rest).append(d)
        pending=rest
        box=seed.box
        if method=='weighted':
            # WBF-inspired, not canonical ensemble WBF. Favor complete boxes.
            pool=[d for d in group if not d.partial] or group
            weights=np.array([max(d.score,1e-9) for d in pool])
            box=tuple(float(v) for v in np.average([d.box for d in pool],axis=0,weights=weights))
        out.append(Detection(box,seed.label,seed.score,seed.frame,tuple(sorted({s for d in group for s in d.sources})), seed.partial if method=='nms' else all(d.partial for d in group)))
    return out

@dataclass(frozen=True)
class Result:
    frame: FrameRef
    width: int
    height: int
    detections: tuple[Detection,...]
    diagnostics: dict

class Detector:
    def __init__(self, backend: Backend, config: Config=Config()): self.backend,self.config=backend,config
    def detect(self,image: np.ndarray,frame: FrameRef) -> Result:
        t=time.perf_counter(); cfg=self.config
        if image.ndim!=3 or image.shape[2]!=3 or image.dtype!=np.uint8 or not image.size:
            raise ValueError('expected nonempty uint8 HWC BGR image')
        h,w=image.shape[:2]; jobs=[]
        if cfg.mode in ('full','hybrid'):
            for size in dict.fromkeys((cfg.full_size,*cfg.full_scales)):
                jobs.append((size,[(f'full:{size}',(0,0,w,h))]))
        if cfg.mode in ('tiled','hybrid'):
            jobs.append((cfg.tile_size,[(f'tile:{i}',b) for i,b in enumerate(tiles(w,h,cfg))]))
        raw=[]; invalid=0; calls=0; predict_s=0.; count=0
        for size,regions in jobs:
            for k in range(0,len(regions),cfg.batch):
                batch=regions[k:k+cfg.batch]
                crops=[np.ascontiguousarray(image[y:Y,x:X]) for _,(x,y,X,Y) in batch]
                tick=time.perf_counter()
                try: predictions=self.backend.predict(crops,size,cfg.confidence)
                except Exception:
                    log.exception('detector failure camera=%s frame=%s',frame.camera_id,frame.frame_id); raise
                predict_s+=time.perf_counter()-tick; calls+=1; count+=len(batch)
                if len(predictions)!=len(batch): raise RuntimeError('backend result count mismatch')
                for (source,(x,y,X,Y)), pred in zip(batch,predictions):
                    for d in pred:
                        if len(d.box)!=4 or not all(math.isfinite(v) for v in (*d.box,d.score)) or not 0<=d.score<=1 or not d.label:
                            invalid+=1; continue
                        if d.score<cfg.confidence: continue
                        a,b,c,e=d.box; cw,ch=X-x,Y-y
                        a,c=max(0,min(cw,a)),max(0,min(cw,c)); b,e=max(0,min(ch,b)),max(0,min(ch,e))
                        if a>=c or b>=e: invalid+=1; continue
                        m=cfg.edge_margin
                        partial=(x>0 and a<=m) or (y>0 and b<=m) or (X<w and c>=cw-m) or (Y<h and e>=ch-m)
                        raw.append(Detection((a+x,b+y,c+x,e+y),d.label,d.score,frame,(source,),partial))
        before=time.perf_counter(); merged=merge_boxes(raw,cfg.iou,cfg.merge); end=time.perf_counter()
        diagnostics=dict(crops=count,batches=calls,raw=len(raw),kept=len(merged),invalid=invalid,removed=len(raw)-len(merged),partial_kept=sum(d.partial for d in merged),predict_ms=predict_s*1000,merge_ms=(end-before)*1000,total_ms=(end-t)*1000,confidence_calibrated=False,calibration_present=frame.calibration_id is not None,possible_truncation=sum(d.partial for d in raw))
        if invalid: log.warning('discarded %s malformed detections',invalid)
        return Result(frame,w,h,tuple(merged),diagnostics)

def cross_camera_candidates(results: Sequence[Result], verified_gate: Callable[[Detection,Detection],bool] | None=None):
    """External calibrated/synchronized gate required; links are NOT global identities.
    No boxes removed; caller owns timing, calibration, geometry and assignment.
    """
    links=[]
    if verified_gate is None: return links
    for i,a in enumerate(results):
        for j in range(i+1,len(results)):
            b=results[j]
            if a.frame.camera_id==b.frame.camera_id or not a.frame.calibration_id or not b.frame.calibration_id: continue
            for u,da in enumerate(a.detections):
                for v,db in enumerate(b.detections):
                    if da.label==db.label and verified_gate(da,db): links.append(((i,u),(j,v)))
    return links

def legacy_lists(result: Result, width: int, height: int):
    """Only for legacy stretch-resize visualization/tracking; not calibrated world output."""
    if width<=0 or height<=0: raise ValueError('invalid target size')
    sx,sy=width/result.width,height/result.height
    return ([(d.box[0]*sx,d.box[1]*sy,d.box[2]*sx,d.box[3]*sy) for d in result.detections], [d.label for d in result.detections], [d.score for d in result.detections])
