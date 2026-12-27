"""Metric stereo VO pilot: LK tracks + previous stereo depth + PnP RANSAC.
No global mapping, loop closure, validated pose covariance or relocalization.
Loss latches until explicit experiment reset; never silently bridges a missing pose.
"""
import cv2
import numpy as np
from ...core import se3_from_rt,se3_inv,se3_compose

class StereoVO:
    def __init__(self,K,T_base_cam):
        self.K=np.asarray(K,float); self.Tbc=T_base_cam; self.T=np.eye(4); self.prev=None; self.lost=False
    def missing(self):
        self.lost=True; self.prev=None
    def step(self,im,depth,mask):
        gray=cv2.cvtColor(im,cv2.COLOR_BGR2GRAY)
        if self.lost: return None,{'state':'LOST','reason':'reset_required','inliers':0}
        if np.count_nonzero(mask)<100:
            self.missing(); return None,{'state':'LOST','reason':'no_metric_depth','inliers':0}
        if self.prev is None:
            self.prev=(gray,depth,mask); return self.T.copy(),{'state':'INIT','reason':'local_origin','inliers':0}
        old,z,valid=self.prev
        pts=cv2.goodFeaturesToTrack(old,700,.008,5,mask=(valid.astype(np.uint8)*255),blockSize=5)
        def fail(reason,n=0):
            self.missing(); return None,{'state':'LOST','reason':reason,'inliers':int(n)}
        if pts is None or len(pts)<20: return fail('too_few_features')
        new,st,_=cv2.calcOpticalFlowPyrLK(old,gray,pts,None,winSize=(21,21),maxLevel=3)
        if new is None: return fail('flow_failure')
        back,sb,_=cv2.calcOpticalFlowPyrLK(gray,old,new,None,winSize=(21,21),maxLevel=3)
        if back is None: return fail('reverse_flow_failure')
        uv=pts.reshape(-1,2); uv1=new.reshape(-1,2); p=np.rint(uv).astype(int); zs=z[p[:,1],p[:,0]]
        ok=(st.ravel()!=0)&(sb.ravel()!=0)&(np.linalg.norm(back.reshape(-1,2)-uv,axis=1)<0.8)&(zs>0)&np.all(np.isfinite(uv1),axis=1)
        uv,uv1,zs=uv[ok],uv1[ok],zs[ok]
        if len(uv)<20: return fail('too_few_consistent_tracks',len(uv))
        xyz=(np.column_stack([uv,np.ones(len(uv))])@np.linalg.inv(self.K).T)*zs[:,None]
        ok,r,t,inl=cv2.solvePnPRansac(xyz,uv1.astype(np.float64),self.K,None,iterationsCount=120,reprojectionError=1.5,confidence=.99,flags=cv2.SOLVEPNP_EPNP)
        n=0 if inl is None else len(inl)
        if not ok or n<15 or n/len(uv)<.45: return fail('pnp_rejected',n)
        ids=inl.ravel(); r,t=cv2.solvePnPRefineLM(xyz[ids],uv1[ids],self.K,None,r,t)
        R=cv2.Rodrigues(r)[0]; T_new_old=se3_from_rt(R,t.ravel())
        if np.linalg.norm(t)>3 or np.linalg.norm(r)>.4: return fail('implausible_increment',n)
        self.T=se3_compose(self.T,se3_compose(self.Tbc,se3_compose(se3_inv(T_new_old),se3_inv(self.Tbc))))
        self.prev=(gray,depth,mask)
        return self.T.copy(),{'state':'OK','reason':None,'inliers':int(n),'inlier_fraction':float(n/len(uv))}
