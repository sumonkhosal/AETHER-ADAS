"""Experimental bidirectional stereo consistency refinement, no ground truth.
Preserves baseline engine; new backend is opt-in. Uses both temporal stereo pairs
and pixel-space residuals rather than treating noisy reconstructed 3D as exact.
"""
import numpy as np
from scipy.optimize import least_squares
from .engine import MultiCameraSLAM, se3_inv, se3_exp, _repair

class StereoConsistentSLAM(MultiCameraSLAM):
    def _relative(self,kf,cur,expected=None):
        base=super()._relative(kf,cur,expected)
        if base is None:return None
        T,diag=base;K=self.rig.K;fb=K[0,0]*self.rig.baseline_m;groups=[]
        def project(x,C):
            q=x@C[:3,:3].T+C[:3,3];z=q[:,2];uv=(q@K.T)[:,:2]/np.maximum(z[:,None],.01)
            result=np.c_[uv,fb/np.maximum(z,.01)];result[z<=.05]=1000;return result
        for v,g in cur.items():
            if v not in kf.features:continue
            f=kf.features[v];i,j=self._match(f,g,indices=True);valid=np.isfinite(g.xyz[j]).all(1);i,j=i[valid],j[valid]
            if len(i)<12:continue
            C=se3_inv(self.rig.extrinsic(v+'_left'));a=f.xyz[i];b=g.xyz[j];u=project(a,C);w=project(b,C);u[:,:2]=f.uv[i];w[:,:2]=g.uv[j]
            # Keep only bidirectionally supported matches, including disparity.
            e=project(a,C@se3_inv(T))-w;back=project(b,C@T)-u
            ok=(np.linalg.norm(e[:,:2],axis=1)<4)&(np.linalg.norm(back[:,:2],axis=1)<4)&(abs(e[:,2])<2)&(abs(back[:,2])<2)
            a,b,u,w=a[ok],b[ok],u[ok],w[ok]
            if len(a)<12:continue
            cell=np.floor(w[:,:2]/[self.rig.width/8,self.rig.height/6]).astype(int);_,idx,cnt=np.unique(cell,axis=0,return_inverse=True,return_counts=True);weight=np.sqrt(np.minimum(1.,4./cnt[idx]))
            groups.append((C,a,b,u,w,weight))
        if sum(len(g[1]) for g in groups)<24:return T,{**diag,'stereo_consistency':'insufficient'}
        def res(d):
            P=_repair(se3_exp(d)@T);I=se3_inv(P);out=[]
            for C,a,b,u,w,weight in groups:
                x=project(a,C@I)-w;y=project(b,C@P)-u
                out.append((np.c_[x,y]*weight[:,None]).ravel())
            return np.concatenate(out)
        before=np.linalg.norm(res(np.zeros(6)));fit=least_squares(res,np.zeros(6),loss='huber',f_scale=1.,max_nfev=12);after=np.linalg.norm(res(fit.x))
        if not np.isfinite(fit.x).all() or after>before or np.linalg.norm(fit.x[:3])>.12 or np.linalg.norm(fit.x[3:])>.04:return T,{**diag,'stereo_consistency':'rejected'}
        return _repair(se3_exp(fit.x)@T),{**diag,'stereo_consistency':'accepted','stereo_consistent_matches':sum(len(g[1]) for g in groups)}

class FrequentKeyframeSLAM(MultiCameraSLAM):
    """Ablation: reduce baseline between temporal keyframes; disable mutable BA
    landmarks to avoid reinforcing potentially moving features. Retains global graph.
    Research option, not default, until held-out evidence establishes benefit.
    """
    def __init__(self,rig=None,**kw):
        from .engine import Rig
        kw.setdefault('keyframe_interval',2);super().__init__(rig or Rig(),**kw)
    def _local_ba(self,kf,cur,T):
        return T,{'local_ba':'disabled_ablation'}

class BackgroundPrioritySLAM(MultiCameraSLAM):
    """Optional static-background preference: reject close-range landmarks if
    enough spatially distributed farther observations remain. No class or truth
    information; distant moving actors can still corrupt the map.
    """
    def _features(self,images,masks):
        features=super()._features(images,masks)
        for view,f in features.items():
            E=self.rig.extrinsic(view+'_left');C=se3_inv(E);z=(f.xyz@C[:3,:3].T+C[:3,3])[:,2]
            far=np.isfinite(z)&(z>=4.)
            if far.sum()<90:continue
            cells=np.floor(f.uv[far]/[self.rig.width/8,self.rig.height/6]).astype(int)
            if len(np.unique(cells,axis=0))>=12:f.xyz[~far]=np.nan
        return features
