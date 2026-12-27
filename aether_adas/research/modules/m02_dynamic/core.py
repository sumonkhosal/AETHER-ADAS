"""Experimental local array API, not an AETHER shared contract."""
from dataclasses import dataclass
from enum import Enum
import numpy as np
import cv2
import logging
import time
log = logging.getLogger(__name__)

class Mode(str, Enum):
    NONE = 'none'
    BOX = 'box'
    INSTANCE = 'instance'
    SEMANTIC = 'semantic'
    GEOMETRY = 'geometry'
    HYBRID = 'hybrid'

@dataclass(frozen=True)
class Settings:
    threshold_px: float = 2.0
    min_background: int = 24
    min_region: int = 8
    min_inlier_ratio: float = .65
    max_homography_ratio: float = .90
    min_grid_cells: int = 4
    moving_fraction: float = .65
    consistent_fraction: float = .15
    unknown_weight: float = .25
    consistent_movable_weight: float = .8
    def __post_init__(self):
        if not (np.isfinite(self.threshold_px) and self.threshold_px > 0 and self.min_background >= 8 and self.min_region >= 1 and 1 <= self.min_grid_cells <= 16):
            raise ValueError('invalid support settings')
        if not (0 <= self.consistent_fraction < self.moving_fraction <= 1 and 0 <= self.unknown_weight <= self.consistent_movable_weight <= 1 and 0 < self.min_inlier_ratio <= 1 and 0 < self.max_homography_ratio <= 1):
            raise ValueError('invalid fraction settings')

@dataclass(frozen=True)
class Region:
    mask: np.ndarray  # current image H,W, boolean; potentially movable only
    label: str = 'movable'
    source: str = 'instance'

@dataclass
class Result:
    reject_mask: np.ndarray  # True means exclude from short-term tracking; not physical motion truth
    unknown_mask: np.ndarray # True means unresolved candidate region
    map_exclude_mask: np.ndarray # conservative exclusion from persistent static map
    weights: np.ndarray # order identical to supplied correspondences; heuristic, not probability
    residual_px: np.ndarray # NaN if unobservable
    region_states: list[str]
    diagnostics: dict


def _sample(mask, p):
    ij = np.floor(p).astype(int)
    return mask[ij[:,1], ij[:,0]]


def sampson_px(F, p, q):
    x = np.c_[p, np.ones(len(p))]; y = np.c_[q, np.ones(len(q))]
    a = x @ F.T; b = y @ F
    den = (a[:,:2]**2).sum(1)+(b[:,:2]**2).sum(1)
    out = np.full(len(p), np.nan)
    good = den > 1e-20
    out[good] = np.abs((y*a).sum(1)[good])/np.sqrt(den[good])
    return out


def _union(regions, shape):
    m = np.zeros(shape, bool)
    for r in regions:
        if r.mask.shape != shape or r.mask.dtype != bool:
            raise ValueError('region mask must be boolean and match image')
        m |= r.mask
    return m


def analyze(shape, previous_xy, current_xy, regions=(), *, previous_regions=(), mode=Mode.HYBRID,
            settings=Settings(), semantic_fresh=True, previous_semantic_fresh=True, valid=None):
    """Two adjacent rectified image grids of equal shape, pixel XY, aligned arrays Nx2.
    Caller owns frame identity, temporal ordering and camera calibration. No world pose inferred.
    Missing semantic evidence must be explicitly marked stale/unavailable. Geometry-only ignores regions.
    """
    t0 = time.perf_counter(); mode = Mode(mode); s = settings
    if len(shape)!=2 or min(shape)<=0: raise ValueError('invalid image shape')
    h,w = shape
    p = np.asarray(previous_xy, float); q = np.asarray(current_xy, float)
    if p.ndim!=2 or p.shape[1]!=2 or p.shape!=q.shape: raise ValueError('expected matching Nx2 arrays')
    n=len(p); regions=list(regions); previous_regions=list(previous_regions)
    candidate=_union(regions,shape); prev_candidate=_union(previous_regions,shape)
    ok=np.isfinite(p).all(1)&np.isfinite(q).all(1)
    for a in (p,q): ok &= (a[:,0]>=0)&(a[:,0]<w)&(a[:,1]>=0)&(a[:,1]<h)
    if valid is not None:
        v=np.asarray(valid)
        if v.shape!=(n,) or v.dtype!=bool: raise ValueError('valid must be boolean N-vector')
        ok &= v
    ids=np.flatnonzero(ok); a=p[ids]; b=q[ids]; inside=_sample(candidate,b); inside_prev=_sample(prev_candidate,a)
    weights=np.zeros(n); weights[ids]=1
    residual=np.full(n,np.nan); reject=np.zeros(shape,bool); unknown=np.zeros(shape,bool); map_exclude=np.zeros(shape,bool)
    states=[]; status='not_requested'; bg_count=0; ratio=None; hratio=None; cells=0
    if mode in (Mode.BOX, Mode.INSTANCE, Mode.SEMANTIC):
        if semantic_fresh:
            reject=candidate.copy(); map_exclude=candidate.copy(); weights[ids[inside]]=0; states=['class_rejected']*len(regions)
        else:
            unknown[:]=True; map_exclude[:]=True; weights[ids]=s.unknown_weight; states=['unknown']*len(regions)
        status='semantic_only' if semantic_fresh else 'semantic_unavailable'
    if mode in (Mode.GEOMETRY, Mode.HYBRID):
        # Prevent likely movable regions in both frames contaminating ego-motion fit.
        bg=np.ones(len(ids),bool) if mode==Mode.GEOMETRY else ~(inside|inside_prev)
        aa,bb=a[bg],b[bg]; bg_count=len(aa); F=None
        status='insufficient_background'
        if mode==Mode.HYBRID and not (semantic_fresh and previous_semantic_fresh):
            status='semantic_unavailable'
        elif bg_count>=s.min_background:
            try:
                # RANSAC is a hypothesis, not a certificate of correct ego-motion.
                f,inliers=cv2.findFundamentalMat(aa,bb,cv2.FM_RANSAC,s.threshold_px,.999,3000)
                if f is not None and f.shape==(3,3) and np.isfinite(f).all() and inliers is not None and np.linalg.norm(f)>0:
                    use=inliers.ravel().astype(bool); ratio=float(use.mean())
                    grid=np.floor(bb[use]/[w/4,h/4]).astype(int)
                    cells=len(np.unique(grid,axis=0))
                    _,hm=cv2.findHomography(aa,bb,cv2.RANSAC,s.threshold_px)
                    hratio=float(hm.mean()) if hm is not None else None
                    status='weak_geometry'
                    if ratio>=s.min_inlier_ratio and cells>=s.min_grid_cells and hratio is not None:
                        if hratio>=s.max_homography_ratio: status='homography_dominant'
                        else: F=f/np.linalg.norm(f); status='geometry_available'
            except cv2.error:
                status='geometry_error'
        if F is not None:
            residual[ids]=sampson_px(F,a,b)
        r=residual[ids]; observed=np.isfinite(r); outlier=observed&(r>s.threshold_px)
        # Cauchy-shaped reliability inside threshold; hard rejection beyond it.
        weights[ids[observed]]=1/(1+(r[observed]/s.threshold_px)**2)
        weights[ids[outlier]]=0
        weights[ids[~observed]]=s.unknown_weight
        if mode==Mode.GEOMETRY:
            # Sparse only: never pretend isolated feature residuals are dense segmentation.
            if F is None: unknown[:]=True; map_exclude[:]=True
            else:
                unknown[:]=True; map_exclude[:]=True
                ij=np.floor(b[outlier]).astype(int); reject[ij[:,1],ij[:,0]]=True
        else:
            map_exclude=candidate.copy()
            if not (semantic_fresh and previous_semantic_fresh) or F is None:
                unknown[:]=True; map_exclude[:]=True
            # Aggregate only tracked samples with valid residuals, not raw object velocity.
            moving=np.zeros(shape,bool)
            for region in regions:
                sel=_sample(region.mask,b)&observed
                state='unknown'
                if sel.sum()>=s.min_region:
                    fraction=float(outlier[sel].mean())
                    if fraction>=s.moving_fraction: state='motion_inconsistent'; moving |= region.mask
                    elif fraction<=s.consistent_fraction: state='static_consistent'
                if state=='unknown': unknown |= region.mask
                states.append(state)
            reject |= moving; unknown &= ~moving
            moving_pts=_sample(moving,b); unknown_pts=_sample(unknown,b)
            weights[ids[inside]]=np.minimum(weights[ids[inside]],s.consistent_movable_weight)
            weights[ids[unknown_pts]]=np.minimum(weights[ids[unknown_pts]],s.unknown_weight)
            weights[ids[moving_pts]]=0
            # Isolated outliers outside regions are rejected as observations only.
            ij=np.floor(b[outlier & ~inside]).astype(int); reject[ij[:,1],ij[:,0]]=True
            map_exclude |= reject
    diagnostics={'mode':mode.value,'status':status,'geometry_available':status=='geometry_available',
        'valid_features':int(ok.sum()),'background_features':bg_count,'inlier_ratio':ratio,'homography_ratio':hratio,
        'inlier_grid_cells':cells,'retained_features':int((weights>0).sum()),'effective_weight_sum':float(weights.sum()),
        'reject_fraction':float(reject.mean()),'unknown_fraction':float(unknown.mean()),
        'semantic_fresh':bool(semantic_fresh),'previous_semantic_fresh':bool(previous_semantic_fresh),
        'latency_ms':(time.perf_counter()-t0)*1000}
    if status not in ('not_requested','semantic_only','geometry_available'): log.debug('dynamic scene degraded: %s', diagnostics)
    return Result(reject,unknown,map_exclude,weights,residual,states,diagnostics)
