"""M17/M04/M06 initial planar baseline. Map-frame DTOs, not F00 odom TrackSet.
Unknown covariance stays unknown. No fusion of correlated camera observations.
"""
from dataclasses import dataclass
import numpy as np
from scipy.optimize import linear_sum_assignment
from ...core import validate_timestamp_ns, ScaleStatus, DepthKind
from ..m01_multicam_slam.engine import VIEWS

@dataclass(frozen=True)
class PositionObservation:
    xy_m: tuple
    label: str
    source: str
    covariance_m2: tuple|None=None
    def __post_init__(self):
        x=np.asarray(self.xy_m,float)
        if x.shape!=(2,) or not np.isfinite(x).all() or not self.label or not self.source:raise ValueError('invalid observation')
        if self.covariance_m2 is not None:
            P=np.asarray(self.covariance_m2,float)
            if P.shape!=(2,2) or not np.isfinite(P).all() or not np.allclose(P,P.T) or np.linalg.eigvalsh(P).min()<=0:raise ValueError('invalid covariance')

class PlanarTracker:
    """Constant velocity state [x,y,vx,vy]; one assignment per timestamp/source.
    If uncertainty is absent, use nominal alpha-beta only, never fabricate covariance.
    """
    def __init__(self):self.tracks={};self.next_id=0;self.stamp=None;self.revision=None
    def step(self,stamp_ns,observations,*,revision=0):
        validate_timestamp_ns(stamp_ns,allow_negative=False)
        if self.stamp is not None and stamp_ns<=self.stamp:raise ValueError('nonmonotonic')
        dt=0 if self.stamp is None else (stamp_ns-self.stamp)/1e9
        if revision!=self.revision or dt>1:self.tracks.clear()
        self.stamp=stamp_ns;self.revision=revision;obs=list(observations);ids=list(self.tracks);F=np.eye(4);F[:2,2:]=dt*np.eye(2);H=np.eye(4)[:2];Q=np.block([[dt**3/3*np.eye(2),dt**2/2*np.eye(2)],[dt**2/2*np.eye(2),dt*np.eye(2)]])*.3
        for k in ids:
            t=self.tracks[k];t['x']=F@t['x'];t['P']=None if t['P'] is None else F@t['P']@F.T+Q
        cost=np.full((len(ids),len(obs)),1e6)
        for i,k in enumerate(ids):
            t=self.tracks[k]
            for j,o in enumerate(obs):
                if (t['label'],t['source'])!=(o.label,o.source):continue
                e=np.asarray(o.xy_m)-t['x'][:2];d=np.linalg.norm(e)
                if d>2.5:continue
                if t['P'] is not None and o.covariance_m2 is not None:
                    S=t['P'][:2,:2]+np.asarray(o.covariance_m2);nis=e@np.linalg.solve(S,e)
                    if nis>13.82:continue  # 99.9% chi-square gate for 2D measurement; still bounded by distance
                    cost[i,j]=nis
                else:cost[i,j]=d
        used=set()
        if cost.size:
            ii,jj=linear_sum_assignment(cost)
            for i,j in zip(ii,jj):
                if cost[i,j]>=1e6:continue
                t=self.tracks[ids[i]];o=obs[j];r=np.asarray(o.xy_m)-t['x'][:2]
                if t['P'] is not None and o.covariance_m2 is not None:
                    R=np.asarray(o.covariance_m2);P=t['P'];K=np.linalg.solve(H@P@H.T+R,H@P).T;A=np.eye(4)-K@H;t['x']+=K@r;t['P']=A@P@A.T+K@R@K.T
                else:
                    t['x'][:2]+=.7*r;t['x'][2:]+=.2*r/max(dt,.05);t['P']=None
                t['last']=stamp_ns;t['hits']+=1;used.add(j)
        for j,o in enumerate(obs):
            if j in used:continue
            self.next_id+=1;P=None
            if o.covariance_m2 is not None:P=np.zeros((4,4));P[:2,:2]=o.covariance_m2;P[2:,2:]=np.eye(2)*9
            self.tracks[self.next_id]={'x':np.r_[o.xy_m,0.,0.],'P':P,'last':stamp_ns,'hits':1,'label':o.label,'source':o.source}
        self.tracks={k:v for k,v in self.tracks.items() if stamp_ns-v['last']<=500_000_000}
        return [{'id':k,'label':t['label'],'source':t['source'],'state':t['x'].tolist(),'covariance':None if t['P'] is None else t['P'].tolist(),'age_ns':str(stamp_ns-t['last']),'confirmed':t['hits']>=3,'forecast_s':[0.,.5,1.,2.,3.],'forecast_xy_m':(t['x'][:2]+np.array([0.,.5,1.,2.,3.])[:,None]*t['x'][2:]).tolist(),'frame':'map','uncertainty_calibrated':False} for k,t in self.tracks.items()]

class StereoObjectAdapter:
    """Per-view surface-location estimate from same-frame detection + axial stereo depth.
    Not true object center/3D bounding box. Map revision resets associations.
    """
    def __init__(self,rig):self.rig=rig;self.tracker=PlanarTracker()
    def step(self,summary,products):
        stamp=int(summary['stamp_ns']);obs=[];T=summary['pose'];revision=summary['slam_diagnostics']['loop_count']
        if T is None:
            self.tracker.tracks.clear();return {'status':'UNAVAILABLE','tracks':[],'reason':'invalid_pose','risk_probability':None}
        T=np.asarray(T,float)
        for v in VIEWS:
            n=v+'_left';d=products['stereo'].get(n)
            if d is None or d.envelope.scale_status!=ScaleStatus.METRIC:continue
            # Only stereo AXIAL_M, never relative neural output.
            if d.envelope.payload.depth_kind!=DepthKind.AXIAL_M:continue
            for box in products['detections'].get(n,()):
                if box.label not in ('person','car','truck','bus','bicycle','motorcycle'):continue
                x0,y0,x1,y1=box.box;u=int((x0+x1)/2);w=int((y0+y1)/2);rx=max(2,int((x1-x0)*.2));ry=max(2,int((y1-y0)*.2));xs=slice(max(0,u-rx),min(self.rig.width,u+rx+1));ys=slice(max(0,w-ry),min(self.rig.height,w+ry+1));z=d.values[ys,xs][d.valid_mask[ys,xs]]
                if len(z)<12:continue
                depth=float(np.median(z));p=np.linalg.solve(self.rig.K,[u,w,1.])*depth;C=T@self.rig.extrinsic(n);p=C[:3,:3]@p+C[:3,3]
                if np.isfinite(p).all():obs.append(PositionObservation(tuple(p[:2]),box.label,n))
        tracks=self.tracker.step(stamp,obs,revision=revision)
        return {'status':'EXPERIMENTAL','tracks':tracks,'frame':'map','map_revision':revision,'metric_validation':'METRIC_UNVALIDATED','risk_probability':None,'reason':'unvalidated pose and unknown joint covariance; no collision probability; surface positions only'}

def relative_path_conflict(ego_xy,agent_xy,half_extent):
    """Exact piecewise-linear axis-aligned overlap test, deterministic only.
    Aligned common sampling grid (including t=0); does not claim probability.
    """
    ego=np.asarray(ego_xy,float);agent=np.asarray(agent_xy,float)
    if ego.shape!=agent.shape:raise ValueError('path shape mismatch')
    a=agent-ego;e=np.asarray(half_extent,float)
    if a.ndim!=2 or a.shape[1]!=2 or len(a)<2 or e.shape!=(2,) or np.any(e<=0) or not np.isfinite(a).all() or not np.isfinite(e).all():raise ValueError('invalid paths')
    for p,q in zip(a[:-1],a[1:]):
        v=q-p;lo,hi=0.,1.
        for k in range(2):
            if abs(v[k])<1e-12:
                if abs(p[k])>e[k]:lo,hi=1.,0.
            else:
                s=sorted([(-e[k]-p[k])/v[k],(e[k]-p[k])/v[k]]);lo=max(lo,s[0]);hi=min(hi,s[1])
        if lo<=hi:return True
    return False

def conditional_cv_risk(ego,agent,joint_covariance,half_extent,*,horizon_s=3.,samples=4096,seed=42):
    """M06-compatible mathematical kernel, local fixture DTO only.
    Joint order [ego x,y,vx,vy, agent x,y,vx,vy]. Samples one relative state
    per path; fixed rectangles and constant velocity. Unknown joint covariance
    means abstain, not an independence assumption. Uncalibrated model probability.
    """
    if joint_covariance is None:return {'status':'UNAVAILABLE','probability':None,'reason':'joint_covariance_unknown','calibrated':False,'advisory_only':True}
    a,b=np.asarray(ego,float),np.asarray(agent,float);P=np.asarray(joint_covariance,float);ext=np.asarray(half_extent,float)
    if a.shape!=(4,) or b.shape!=(4,) or P.shape!=(8,8) or ext.shape!=(2,) or not np.isfinite(np.r_[a,b,P.ravel(),ext,horizon_s]).all() or np.any(ext<=0) or not np.allclose(P,P.T,atol=1e-10,rtol=0) or np.linalg.eigvalsh(P).min()<-1e-10 or not 0<horizon_s<=30 or type(samples)!=int or not 1<=samples<=100000 or type(seed)!=int or seed<0:raise ValueError('invalid risk inputs')
    J=np.c_[-np.eye(4),np.eye(4)];C=J@P@J.T;draw=np.random.default_rng(seed).multivariate_normal(b-a,C,size=samples,method='eigh');p,v=draw[:,:2],draw[:,2:]
    with np.errstate(divide='ignore',invalid='ignore'):
        l=(-ext-p)/v;u=(ext-p)/v
    stationary=abs(v)<1e-12;outside=abs(p)>ext
    lo=np.where(stationary,np.where(outside,np.inf,-np.inf),np.minimum(l,u));hi=np.where(stationary,np.where(outside,-np.inf,np.inf),np.maximum(l,u));start=np.maximum(0.,lo.max(1));end=np.minimum(horizon_s,hi.min(1));hits=int(np.sum(start<=end));q=hits/samples;z=1.959963984540054;den=1+z*z/samples;mid=(q+z*z/(2*samples))/den;radius=z*np.sqrt(q*(1-q)/samples+z*z/(4*samples*samples))/den
    return {'status':'EXPERIMENTAL_CONDITIONAL','probability':q,'mc_ci95':[max(0.,mid-radius),min(1.,mid+radius)],'calibrated':False,'advisory_only':True,'samples':samples,'horizon_s':horizon_s,'model':'joint Gaussian initial state, constant velocity, axis-aligned fixed rectangles; MC interval not epistemic uncertainty'}
