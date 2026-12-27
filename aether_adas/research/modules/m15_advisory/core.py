"""Experimental advisory-only contracts. No vehicle-control API."""
from dataclasses import dataclass
from typing import Protocol
import hashlib, json, math, time, logging

LOG = logging.getLogger('aether.vlm')
CODES = frozenset({'pedestrian_present','vehicle_present','occlusion_review','roadworks_review','visibility_review','intersection_review','unusual_object_review'})
REVIEW_CODES = frozenset(c for c in CODES if c.endswith('_review'))
MAX_BYTES = 16_384

def require(ok, reason):
    if not ok: raise ValueError(reason)

def valid_id(x):
    return isinstance(x,str) and 0 < len(x) <= 128 and all(c.isalnum() or c in '-_.:' for c in x)

def finite(x):
    return type(x) in (float,int) and math.isfinite(x)

@dataclass(frozen=True)
class Evidence:
    id: str
    code: str
    source: str
    observed_s: float
    valid_until_s: float
    confidence: float  # upstream score, not calibrated probability
    def __post_init__(self):
        require(valid_id(self.id) and valid_id(self.source) and self.code in CODES,'bad_evidence')
        require(finite(self.observed_s) and finite(self.valid_until_s) and self.observed_s <= self.valid_until_s,'bad_evidence_time')
        require(finite(self.confidence) and 0 <= self.confidence <= 1,'bad_evidence_confidence')

@dataclass(frozen=True)
class Scene:
    epoch: str  # caller changes on reset/seek/source switch
    scene_id: str
    clock_id: str  # supplied by master adapter; never inferred from FPS
    event_s: float
    valid_until_s: float
    health: str  # normal/degraded/failed/unknown; not a new global health contract
    evidence: tuple[Evidence,...] = ()
    image: bytes | None = None  # optional, already time-aligned by caller
    image_id: str | None = None
    image_source: str | None = None
    image_observed_s: float | None = None
    def __post_init__(self):
        require(all(valid_id(x) for x in (self.epoch,self.scene_id,self.clock_id)), 'bad_scene_id')
        require(finite(self.event_s) and finite(self.valid_until_s) and self.event_s <= self.valid_until_s,'bad_scene_time')
        require(self.health in ('normal','degraded','failed','unknown'),'bad_health')
        require(type(self.evidence) is tuple and len(self.evidence)<=128 and all(isinstance(e,Evidence) for e in self.evidence),'bad_evidence_list')
        require(len({e.id for e in self.evidence})==len(self.evidence),'duplicate_evidence')
        if self.image is not None:
            require(type(self.image) is bytes and 0<len(self.image)<=2_000_000 and valid_id(self.image_id) and valid_id(self.image_source),'bad_image')
            require(finite(self.image_observed_s) and self.image_observed_s==self.event_s,'image_not_aligned')
            require(self.image_id not in {e.id for e in self.evidence},'duplicate_image_id')
        else: require(all(x is None for x in (self.image_id,self.image_source,self.image_observed_s)),'image_metadata_without_image')
    @property
    def key(self): return (self.epoch,self.scene_id,self.clock_id,self.event_s)
    def active_evidence(self):
        return tuple(e for e in self.evidence if e.observed_s<=self.event_s<=e.valid_until_s)

@dataclass(frozen=True)
class Advisory:
    code: str
    status: str  # evidence_supported or unverified_review
    evidence_ids: tuple[str,...]
    model_score: float  # explicitly uncalibrated
    valid_until_s: float
    provenance: tuple[str,...]

@dataclass(frozen=True)
class Result:
    key: tuple
    backend: str
    advisories: tuple[Advisory,...]
    reason: str
    latency_s: float
    valid_until_s: float
    completed_mono_s: float
    @property
    def abstained(self): return not self.advisories

class Backend(Protocol):
    name: str
    def infer(self, scene: Scene) -> str: ...

def unique_pairs(pairs):
    out={}
    for k,v in pairs:
        require(k not in out,'duplicate_json_key'); out[k]=v
    return out

def parse(raw):
    require(isinstance(raw,str) and len(raw.encode('utf-8'))<=MAX_BYTES,'output_size')
    return json.loads(raw,object_pairs_hook=unique_pairs,parse_constant=lambda x: (_ for _ in ()).throw(ValueError('nonfinite_json')))

def validate(scene,raw, min_score=.65):
    require(scene.health=='normal','health_abstain')
    obj=parse(raw)
    require(type(obj) is dict and set(obj)=={'advisories'},'invalid_schema')
    rows=obj['advisories']; require(type(rows) is list and len(rows)<=8,'invalid_rows')
    active={e.id:e for e in scene.active_evidence()}; output=[]; seen=set()
    for r in rows:
        require(type(r) is dict and set(r)=={'code','evidence_ids','score'},'invalid_row_schema')
        code,ids,score=r['code'],r['evidence_ids'],r['score']
        require(type(code) is str and code in CODES and code not in seen,'unknown_or_duplicate_code'); seen.add(code)
        require(type(ids) is list and 1<=len(ids)<=8 and all(valid_id(x) for x in ids) and len(set(ids))==len(ids),'invalid_refs')
        require(finite(score) and 0<=score<=1,'invalid_score')
        expiry=scene.valid_until_s
        if all(x in active and active[x].code==code for x in ids):
            status='evidence_supported'; expiry=min([expiry]+[active[x].valid_until_s for x in ids]); prov=tuple(active[x].source for x in ids)
            if any(active[x].confidence<min_score for x in ids): continue
        elif code in REVIEW_CODES and scene.image is not None and ids==[scene.image_id]:
            status='unverified_review'; prov=(scene.image_source, 'sha256:'+hashlib.sha256(scene.image).hexdigest())
        else: raise ValueError('unsupported_evidence')
        if score>=min_score: output.append(Advisory(code,status,tuple(ids),float(score),expiry,prov))
    return tuple(output)

def evaluate(scene, backend, *, min_score=.65, deadline_s=1., clock=time.monotonic):
    require(finite(min_score) and 0<=min_score<=1 and finite(deadline_s) and deadline_s>0,'bad_policy')
    start=clock(); reason='ok'; rows=()
    if scene.health!='normal': reason='health_abstain'
    else:
        try: rows=validate(scene,backend.infer(scene),min_score)
        except Exception as exc:
            # Never log model text, images or arbitrary exception messages.
            reason='rejected_output' if isinstance(exc,(ValueError,TypeError,KeyError)) else 'backend_error'
    end=clock(); latency=end-start
    if latency>deadline_s: reason='deadline_exceeded'; rows=()
    if reason=='ok' and not rows: reason='abstain'
    result=Result(scene.key,backend.name,rows,reason,latency,min([scene.valid_until_s]+[r.valid_until_s for r in rows]),end)
    LOG.info('advisory_result',extra={'scene_id':scene.scene_id,'backend':backend.name,'reason':reason,'latency_s':latency,'count':len(rows)})
    return result

def current(result, *, epoch, clock_id, event_s, health, max_wall_age_s=1., now_mono_s=None):
    """Consumer must supply trusted current master context, even when paused."""
    now=time.monotonic() if now_mono_s is None else now_mono_s
    return (health=='normal' and result.key[0]==epoch and result.key[2]==clock_id and finite(event_s) and result.key[3]<=event_s<=result.valid_until_s and 0<=now-result.completed_mono_s<=max_wall_age_s)
