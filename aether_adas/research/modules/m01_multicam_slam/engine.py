"""AETHER-SLAM research baseline: four synchronized pinhole RGB cameras in two
rectified stereo pairs, sparse keyframe map, joint rig tracking, loop graph.
Uses F00 FLU/RDF transforms. No truth, learned weights, or actuator inputs.
"""
from dataclasses import dataclass
import time
import cv2
import numpy as np
from scipy.optimize import least_squares
from scipy.sparse import lil_matrix
from ...core import R_BASE_CAM_IDEAL, se3_from_rt as _f00_from_rt, se3_inv as _f00_inv, se3_exp as _f00_exp, se3_log as _f00_log, validate_timestamp_ns, TransformEstimate, rotation_to_quaternion_xyzw

def _repair(T):
    """Repair bounded numerical roundoff only; reject non-rigid transformations."""
    T=np.asarray(T,float)
    if T.shape!=(4,4) or not np.isfinite(T).all() or np.max(np.abs(T[3]-[0,0,0,1]))>1e-9:raise ValueError('invalid homogeneous transform')
    R=T[:3,:3];u,_,v=np.linalg.svd(R);Q=u@v
    if np.linalg.det(Q)<=0 or np.max(np.abs(Q-R))>1e-7:raise ValueError('SE3 rotation repair exceeds tolerance')
    return _f00_from_rt(Q,T[:3,3])

def se3_from_rt(R,t):
    return _repair(_f00_from_rt(R,t,tol=1e-7))
def se3_exp(delta):return _repair(_f00_exp(delta))
def se3_inv(T):return _f00_inv(_repair(T))
def se3_log(T):return _f00_log(_repair(T))

VIEWS=('front','rear')
CAMERAS=tuple(f'{v}_{s}' for v in VIEWS for s in ('left','right'))

@dataclass(frozen=True)
class Rig:
    width:int=320
    height:int=192
    focal_px:float=210.
    baseline_m:float=.50
    mount_z_m:float=1.6
    mount_x_m:float=.8
    def __post_init__(self):
        if type(self.width)!=int or type(self.height)!=int or not 160<=self.width<=1920 or not 96<=self.height<=1080: raise ValueError('image dimensions')
        if not np.isfinite([self.focal_px,self.baseline_m,self.mount_z_m,self.mount_x_m]).all() or min(self.focal_px,self.baseline_m,self.mount_z_m)<=0: raise ValueError('rig parameters')
    @property
    def K(self):return np.array([[self.focal_px,0,(self.width-1)/2],[0,self.focal_px,(self.height-1)/2],[0,0,1.]])
    def extrinsic(self,name):
        if name not in CAMERAS:raise ValueError('unknown camera')
        view,side=name.split('_'); yaw=np.eye(3) if view=='front' else np.diag([-1.,-1.,1.])
        return se3_from_rt(yaw@R_BASE_CAM_IDEAL,yaw@np.array([self.mount_x_m,self.baseline_m/2*(1 if side=='left' else -1),self.mount_z_m]))

@dataclass
class Features:
    uv:np.ndarray
    desc:np.ndarray
    xyz:np.ndarray  # stereo points in rig frame; NaN for no metric disparity

@dataclass
class Keyframe:
    seq:int
    T:np.ndarray  # T_map_base
    features:dict

@dataclass
class Estimate:
    seq:int
    stamp_ns:int
    T_map_base:np.ndarray|None
    state:str
    diagnostics:dict
    def to_f00_transform(self, *, rig_frame='camera_rig'):
        """Map pose only. Not a continuous odom pose or calibrated vehicle base pose."""
        if self.T_map_base is None:return None
        T=self.T_map_base
        return TransformEstimate('map',rig_frame,rotation_to_quaternion_xyzw(T[:3,:3]),translation_m=T[:3,3],map_revision=self.diagnostics['loop_count'])

class MultiCameraSLAM:
    def __init__(self,rig=Rig(),*,max_keyframes=100,keyframe_interval=4,loop_gap=16):
        if not 8<=max_keyframes<=500 or keyframe_interval<1 or loop_gap<2*keyframe_interval:raise ValueError('invalid map limits')
        self.rig=rig;self.max_keyframes=max_keyframes;self.interval=keyframe_interval;self.loop_gap=loop_gap
        self.orb=cv2.ORB_create(nfeatures=1100,edgeThreshold=13,patchSize=31,fastThreshold=9)
        self.bf=cv2.BFMatcher(cv2.NORM_HAMMING)
        nd=min(64,((rig.width-32)//16)*16)
        self.sgbm=cv2.StereoSGBM_create(minDisparity=0,numDisparities=nd,blockSize=5,P1=8*25,P2=32*25,disp12MaxDiff=1,uniquenessRatio=8,speckleWindowSize=40,speckleRange=2)
        self.keyframes=[];self.edges=[];self.history=[];self.last_stamp=None;self.last_seq=-1;self.lost=False;self.last_pose=None;self.last_anchor=None;self.loop_count=0;self.recoveries=0
    def _features(self,images,masks):
        out={}; K=self.rig.K
        for view in VIEWS:
            l,r=view+'_left',view+'_right'
            if l not in images:continue
            a=images[l]; b=images.get(r)
            if b is None:continue  # declared pair is the metric observation unit
            for im in (a,b):
                if im.dtype!=np.uint8 or im.shape!=(self.rig.height,self.rig.width,3):raise ValueError('expected calibrated BGR image')
            a=cv2.cvtColor(a,cv2.COLOR_BGR2GRAY);b=cv2.cvtColor(b,cv2.COLOR_BGR2GRAY)
            if a.std()<3 or b.std()<3:continue
            mask=masks.get(l)
            if mask is not None:
                if mask.shape!=a.shape or mask.dtype!=np.bool_:raise ValueError('static keep mask must be bool and image sized')
                mask=mask.astype(np.uint8)*255
            kp,d=self.orb.detectAndCompute(a,mask)
            if d is None or len(d)<12:continue
            uv=np.array([k.pt for k in kp],float); p=np.rint(uv).astype(int)
            disp=self.sgbm.compute(a,b).astype(np.float32)/16
            ds=disp[p[:,1],p[:,0]]; good=(ds>2)&(ds<self.sgbm.getNumDisparities()-1)
            right_mask=masks.get(r)
            if right_mask is not None:
                if right_mask.shape!=b.shape or right_mask.dtype!=np.bool_:raise ValueError('right static keep mask must be bool and image sized')
                xr=np.rint(uv[:,0]-ds).astype(int); inside=(xr>=0)&(xr<b.shape[1]); good &= inside & right_mask[p[:,1],np.clip(xr,0,b.shape[1]-1)]
            # reject disparity discontinuities (depth edges are often mismatched).
            local=cv2.medianBlur(disp,5)[p[:,1],p[:,0]]; good&=abs(ds-local)<1.5
            xyz=np.full((len(uv),3),np.nan); z=K[0,0]*self.rig.baseline_m/ds[good]
            cam=np.c_[uv[good],np.ones(good.sum())]@np.linalg.inv(K).T*z[:,None]
            E=self.rig.extrinsic(l);xyz[good]=cam@E[:3,:3].T+E[:3,3]
            out[view]=Features(uv,d,xyz)
        return out
    def _match(self,ref,cur,indices=False):
        if len(ref.desc)<2 or len(cur.desc)<2:return (np.empty(0,int),np.empty(0,int)) if indices else (np.empty((0,3)),np.empty((0,2)))
        def ratio(a,b):return {m.queryIdx:m.trainIdx for pair in self.bf.knnMatch(a,b,k=2) if len(pair)==2 for m,n in [pair] if m.distance<.8*n.distance and m.distance<=65}
        f=ratio(ref.desc,cur.desc); rev=ratio(cur.desc,ref.desc)
        pairs=[(i,j) for i,j in f.items() if rev.get(j)==i and np.isfinite(ref.xyz[i]).all()]
        if not pairs:return (np.empty(0,int),np.empty(0,int)) if indices else (np.empty((0,3)),np.empty((0,2)))
        i,j=np.array(pairs).T;return (i,j) if indices else (ref.xyz[i],cur.uv[j])
    def _relative(self,kf,cur,expected=None):
        """Independent visual T_reference_current; joint pose refined across views."""
        obs={v:self._match(kf.features[v],cur[v]) for v in cur if v in kf.features}
        obs={v:(x,u) for v,(x,u) in obs.items() if len(x)>=8}; candidates=[]
        K=self.rig.K
        for v,(x,u) in obs.items():
            try:
                ok,r,t,inl=cv2.solvePnPRansac(x,u,K,None,iterationsCount=120,reprojectionError=2.5,confidence=.995,flags=cv2.SOLVEPNP_EPNP)
                if ok and inl is not None and len(inl)>=8:
                    T_cam_ref=se3_from_rt(cv2.Rodrigues(r)[0],t.ravel()); candidates.append(se3_inv(T_cam_ref)@se3_inv(self.rig.extrinsic(v+'_left')))
            except cv2.error:continue
        if expected is not None:expected=_repair(expected);candidates.append(expected)
        if not candidates:return None
        def errors(T):
            out={}
            for v,(x,u) in obs.items():
                C=se3_inv(T@self.rig.extrinsic(v+'_left')); q=x@C[:3,:3].T+C[:3,3]; z=q[:,2]; uv=(q@K.T)[:,:2]/np.maximum(z[:,None],.01)
                e=uv-u;e[z<=.05]=1000;out[v]=e
            return out
        def innovation(T):
            if expected is None:return 0.,0.
            q=se3_log(se3_inv(expected)@T);return float(np.linalg.norm(q[:3])),float(np.linalg.norm(q[3:]))
        def score(T):
            # Cap spatially concentrated support and balance the independent camera views.
            supports=[]
            for v,e in errors(T).items():
                good=np.linalg.norm(e,axis=1)<3;uv=obs[v][1][good]
                cells=np.floor(uv/[self.rig.width/8,self.rig.height/6]).astype(int)
                if len(cells):_,counts=np.unique(cells,axis=0,return_counts=True);supports.append(float(np.minimum(counts,5).sum()))
                else:supports.append(0.)
            a,b=innovation(T)
            if expected is not None and (a>.26 or b>.12):return -1e6
            return sum(supports)+.7*min(supports,default=0)-30*a-35*b
        T=_repair(max(candidates,key=score))
        if score(T)<0:return None
        total=sum(len(x) for x,u in obs.values()); init=errors(T)
        sel={v:np.linalg.norm(e,axis=1)<4 for v,e in init.items()}; n=sum(s.sum() for s in sel.values())
        if n<18:return None
        weights={}
        for v,(x,u) in obs.items():
            uv=u[sel[v]];cells=np.floor(uv/[self.rig.width/8,self.rig.height/6]).astype(int)
            if len(cells):_,idx,cnt=np.unique(cells,axis=0,return_inverse=True,return_counts=True);weights[v]=np.sqrt(np.minimum(1.,5./cnt[idx]))
            else:weights[v]=np.empty(0)
        def residual(d):return np.concatenate([(e[sel[v]]*weights[v][:,None]).ravel() for v,e in errors(se3_exp(d)@T).items()])
        fit=least_squares(residual,np.zeros(6),loss='huber',f_scale=1.5,max_nfev=18)
        P=_repair(se3_exp(fit.x)@T); e=errors(P); support={v:int((np.linalg.norm(a,axis=1)<3).sum()) for v,a in e.items()}; n=sum(support.values())
        if n<18 or n/total<.40:return None
        a,b=innovation(P)
        if expected is not None and (a>.22 or b>.10):return None
        # Reject poor geometric conditioning, e.g. tiny image patch / nearly singular pose.
        s=np.linalg.svd(fit.jac,compute_uv=False)
        if len(s)<6 or s[-1]<1e-4 or s[0]/s[-1]>1e5:return None
        return P,{'inliers':n,'matches':total,'support':support,'views_used':sum(v>=8 for v in support.values()),'rmse_px':float(np.sqrt(np.mean(np.concatenate([a[np.linalg.norm(a,axis=1)<3].ravel() for a in e.values()])**2)))}
    def _local_ba(self,kf,cur,T):
        """Two-keyframe local bundle adjustment, anchor pose fixed. Both stereo
        measurements reconstructed from SGBM disparities, not independent priors.
        Optimize relative rig pose plus selected metric landmarks; robust loss.
        """
        K=self.rig.K;groups=[];count=0
        def project(x,C):
            q=x@C[:3,:3].T+C[:3,3];uv=(q@K.T)[:,:2]/np.maximum(q[:,2:3],.01)
            ur=uv[:,0]-K[0,0]*self.rig.baseline_m/np.maximum(q[:,2],.01)
            a=np.c_[uv,ur];a[q[:,2]<=.05]=1000;return a
        for v in cur:
            if v not in kf.features:continue
            f=kf.features[v];g=cur[v];i,j=self._match(f,g,indices=True);A=se3_inv(self.rig.extrinsic(v+'_left'));B=se3_inv(T@self.rig.extrinsic(v+'_left'))
            ok=np.isfinite(g.xyz[j]).all(1)&(np.linalg.norm(project(f.xyz[i],B)[:,:2]-g.uv[j],axis=1)<2.5)
            i,j=i[ok],j[ok]
            if len(i)<12:continue
            take=np.linspace(0,len(i)-1,min(30,len(i)),dtype=int);i,j=i[take],j[take];x=f.xyz[i].copy()
            a=project(x,A);b=project(g.xyz[j],A);a[:,:2]=f.uv[i];b[:,:2]=g.uv[j]
            groups.append((v,f,i,x,a,b,count));count+=len(i)
        if count<24:return T,{'local_ba':'insufficient_stereo_correspondence'}
        x0=np.zeros(6+3*count);pattern=lil_matrix((6*count,len(x0)),dtype=int)
        for k in range(count):pattern[6*k:6*k+6,:6]=1;pattern[6*k:6*k+6,6+3*k:9+3*k]=1
        def residual(d):
            P=se3_exp(d[:6])@T;out=[]
            for v,f,i,x,a,b,off in groups:
                x=x+d[6+3*off:6+3*(off+len(i))].reshape(-1,3);A=se3_inv(self.rig.extrinsic(v+'_left'));B=se3_inv(P@self.rig.extrinsic(v+'_left'));out.append(np.c_[project(x,A)-a,project(x,B)-b].ravel())
            return np.concatenate(out)
        before=float(np.linalg.norm(residual(x0)));fit=least_squares(residual,x0,jac_sparsity=pattern.tocsr(),loss='huber',f_scale=1.,max_nfev=15);after=float(np.linalg.norm(residual(fit.x)))
        if not np.isfinite(fit.x).all() or after>before or np.linalg.norm(fit.x[:3])>.12 or np.linalg.norm(fit.x[3:6])>.03:return T,{'local_ba':'rejected','ba_before':before,'ba_after':after}
        # Do not publish a changed pose without stable positive-depth landmarks.
        for v,f,i,x,a,b,off in groups:
            update=fit.x[6+3*off:6+3*(off+len(i))].reshape(-1,3)
            if np.max(np.linalg.norm(update,axis=1))>2:return T,{'local_ba':'landmark_update_rejected'}
        for v,f,i,x,a,b,off in groups:f.xyz[i]=x+fit.x[6+3*off:6+3*(off+len(i))].reshape(-1,3)
        return _repair(se3_exp(fit.x[:6])@T),{'local_ba':'accepted','ba_points':count,'ba_before':before,'ba_after':after,'ba_converged':bool(fit.success)}
    def _graph(self):
        n=len(self.keyframes); raw=[k.T.copy() for k in self.keyframes]; edges=self.edges
        pattern=lil_matrix((6*len(edges),6*(n-1)),dtype=int)
        for k,(i,j,z,kind) in enumerate(edges):
            for a in (i,j):
                if a:pattern[6*k:6*k+6,6*(a-1):6*a]=1
        def poses(x):return [raw[0]]+[_repair(se3_exp(x[6*(i-1):6*i])@raw[i]) for i in range(1,n)]
        # Fixed heuristic weighting, not a calibrated information matrix; no covariance claim.
        def fun(x):
            P=poses(x);return np.concatenate([se3_log(se3_inv(z)@se3_inv(P[i])@P[j])*np.array([1,1,1,3,3,3]) for i,j,z,kind in edges])
        x=np.zeros(6*(n-1)); before=float(np.linalg.norm(fun(x)))
        fit=least_squares(fun,x,jac_sparsity=pattern.tocsr(),loss='soft_l1',f_scale=.1,max_nfev=30)
        after=float(np.linalg.norm(fun(fit.x)))
        if np.isfinite(fit.x).all() and after<=before+1e-8:
            for k,p in zip(self.keyframes,poses(fit.x)):k.T=p
            return {'graph_before':before,'graph_after':after,'graph_converged':bool(fit.success)}
        return {'graph_rejected':True}
    def step(self,seq,stamp_ns,images,static_masks=None):
        validate_timestamp_ns(stamp_ns,allow_negative=False)
        if type(seq)!=int or seq<=self.last_seq or (self.last_stamp is not None and stamp_ns<=self.last_stamp):raise ValueError('out of order or duplicate frame')
        if set(images)-set(CAMERAS):raise ValueError('unknown camera')
        self.last_seq=seq;self.last_stamp=stamp_ns; started=time.perf_counter();cur=self._features(images,static_masks or {});feature_ms=(time.perf_counter()-started)*1000;ba_ms=0.;loop_ms=0.
        def finish(T,state,diag,anchor=None):
            diag.update(feature_ms=feature_ms,ba_ms=ba_ms,loop_ms=loop_ms,map_capacity_reached=len(self.keyframes)>=self.max_keyframes,latency_ms=(time.perf_counter()-started)*1000,keyframes=len(self.keyframes),loop_count=self.loop_count,metric_status='METRIC_UNVALIDATED' if T is not None else 'INVALID',covariance_status='not_estimated')
            e=Estimate(seq,stamp_ns,None if T is None else _repair(T),state,diag); self.history.append((e,anchor,None if T is None or anchor is None else _repair(se3_inv(self.keyframes[anchor].T)@e.T_map_base)));return e
        metric=sum(int(np.isfinite(f.xyz).all(1).sum()) for f in cur.values())
        if not self.keyframes:
            if metric<40:return finish(None,'LOST',{'reason':'insufficient_stereo_features'})
            self.keyframes.append(Keyframe(seq,np.eye(4),cur));self.last_pose=np.eye(4);self.last_anchor=0;return finish(self.last_pose,'INIT',{'views_used':len(cur)},0)
        recent=list(range(max(0,len(self.keyframes)-3),len(self.keyframes)))[::-1]
        # Global search after loss; bounded map, no network/GT retrieval.
        ids=recent if not self.lost else list(range(len(self.keyframes)-1,-1,-1))
        hits=[];prior=None
        # Constant-velocity prediction is a hypothesis/rejection gate only, never emitted as a pose.
        if not self.lost and len(self.history)>=2:
            (e0,a0,z0),(e1,a1,z1)=self.history[-2:]
            if a0 is not None and a1 is not None and e1.seq==e0.seq+1 and seq==e1.seq+1:
                dt=e1.stamp_ns-e0.stamp_ns;ratio=(stamp_ns-e1.stamp_ns)/dt if dt>0 else 0.
                if .5<=ratio<=2.:
                    P0=_repair(self.keyframes[a0].T@z0);P1=_repair(self.keyframes[a1].T@z1);prior=_repair(P1@se3_exp(se3_log(se3_inv(P0)@P1)*ratio))
        for i in ids:
            expected=None if prior is None else _repair(se3_inv(self.keyframes[i].T)@prior)
            a=self._relative(self.keyframes[i],cur,expected)
            if a is not None:
                rel,d=a; T=_repair(self.keyframes[i].T@rel)
                if not self.lost and self.last_pose is not None and np.linalg.norm(T[:3,3]-self.last_pose[:3,3])>2.5:continue
                hits.append((i,rel,d,T))
                if not self.lost:break
        if not hits and not self.lost:
            self.lost=True
            return finish(None,'LOST',{'reason':'no_geometrically_verified_pose'})
        if not hits:return finish(None,'LOST',{'reason':'relocalization_failed'})
        i,rel,d,T=max(hits,key=lambda h:h[2]['inliers']); was_lost=self.lost
        if was_lost:
            # Reject conflicting strong hypotheses instead of silently choosing a false place.
            if any(h[2]['inliers']>=.85*d['inliers'] and (np.linalg.norm(h[3][:3,3]-T[:3,3])>1 or np.linalg.norm(se3_log(se3_inv(T)@h[3])[3:])>.2) for h in hits):return finish(None,'LOST',{'reason':'ambiguous_relocalization'})
            self.recoveries+=1
        self.lost=False;anchor=i
        if metric>=40 and len(self.keyframes)<self.max_keyframes and (seq-self.keyframes[-1].seq>=self.interval or was_lost):
            bt=time.perf_counter();rel,bd=self._local_ba(self.keyframes[i],cur,rel);ba_ms=(time.perf_counter()-bt)*1000;d.update(bd);T=_repair(self.keyframes[i].T@rel)
            j=len(self.keyframes);self.keyframes.append(Keyframe(seq,_repair(T),cur));self.edges.append((i,j,rel.copy(),'tracking'));anchor=j
            # Independently match separated historical views, not synthetic pose proximity alone.
            lt=time.perf_counter()
            for old in range(j):
                if old==i or seq-self.keyframes[old].seq<self.loop_gap:continue
                if np.linalg.norm(self.keyframes[old].T[:3,3]-T[:3,3])>.55:continue
                if max(np.linalg.norm(k.T[:3,3]-self.keyframes[old].T[:3,3]) for k in self.keyframes[old:j])<.8:continue
                a=self._relative(self.keyframes[old],cur)
                if a is None:continue
                z,ld=a; alt=self.keyframes[old].T@z; delta=se3_log(se3_inv(T)@alt)
                if ld['inliers']<35 or ld['views_used']<2 or np.linalg.norm(delta[:3])>1.5 or np.linalg.norm(delta[3:])>.2:continue
                self.edges.append((old,j,z.copy(),'loop'));gd=self._graph()
                if gd.get('graph_rejected'):self.edges.pop();continue
                self.loop_count+=1;d.update(loop_anchor=self.keyframes[old].seq,**gd);T=self.keyframes[j].T.copy();break
            loop_ms=(time.perf_counter()-lt)*1000
        self.last_pose=T.copy();self.last_anchor=anchor
        return finish(T,'RELOCALIZED' if was_lost else 'OK',d,anchor)
    def corrected_trajectory(self):
        return [(e.seq,e.stamp_ns,None if a is None else _repair(self.keyframes[a].T@z),e.state) for e,a,z in self.history]
    def map_points(self):
        pts=[]
        for k in self.keyframes:
            for f in k.features.values():
                x=f.xyz[np.isfinite(f.xyz).all(1)];pts.append(x@k.T[:3,:3].T+k.T[:3,3])
        return np.concatenate(pts) if pts else np.empty((0,3))
    def save_map(self,path):
        from pathlib import Path
        import json
        p=Path(path);p.mkdir(parents=True,exist_ok=False)
        meta={'schema':'aether.multicam.map.v1','rig':vars(self.rig),'seqs':[k.seq for k in self.keyframes],'scale':'METRIC_UNVALIDATED','loop_count':self.loop_count}
        arrays={'poses':np.array([k.T for k in self.keyframes]),'points_map':self.map_points()}
        for i,k in enumerate(self.keyframes):
            for v,f in k.features.items():
                for name in ('uv','desc','xyz'):arrays[f'{i}_{v}_{name}']=getattr(f,name)
        np.savez_compressed(p/'keyframes.npz',**arrays);(p/'manifest.json').write_text(json.dumps(meta,indent=2))
    @classmethod
    def load_map(cls,path):
        from pathlib import Path
        import json
        p=Path(path);m=json.loads((p/'manifest.json').read_text());
        if m['schema']!='aether.multicam.map.v1':raise ValueError('unknown map schema')
        obj=cls(Rig(**m['rig']));
        with np.load(p/'keyframes.npz',allow_pickle=False) as a:
            for i,seq in enumerate(m['seqs']):
                f={v:Features(*(a[f'{i}_{v}_{k}'] for k in ('uv','desc','xyz'))) for v in VIEWS if f'{i}_{v}_uv' in a};obj.keyframes.append(Keyframe(seq,a['poses'][i],f))
        # Loaded maps are localization-only: no disconnected pose-graph updates.
        obj.max_keyframes=len(obj.keyframes);obj.lost=True;return obj
