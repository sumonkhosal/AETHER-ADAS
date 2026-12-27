"""Independent textured analytic ray tracer, not CARLA."""
import cv2
import numpy as np
from .engine import Rig,CAMERAS
from ...core import se3_from_rt
class Scene:
    def __init__(self,rig,seed):
        self.rig=rig; rng=np.random.default_rng(seed);self.textures=[]
        for i in range(10):
            a=rng.integers(10,246,(512,512),dtype=np.uint8); b=cv2.resize(rng.integers(20,235,(128,128),dtype=np.uint8),(512,512));self.textures.append(cv2.addWeighted(a,.45,b,.55,0))
        self.boxes=[([4.,-2.6,0.],[5.4,-1.7,2.4]),([-4.,1.8,0.],[-2.9,3.,2.8]),([6.5,2.,0.],[8.,3.,1.6]),([-8.,-3.,0.],[-6.5,-1.9,1.9])]
        u,v=np.meshgrid(np.arange(rig.width),np.arange(rig.height));self.rays=np.stack([(u-rig.K[0,2])/rig.focal_px,(v-rig.K[1,2])/rig.focal_px,np.ones_like(u)],-1)
    def image(self,T,name):
        C=T@self.rig.extrinsic(name);o=C[:3,3];r=self.rays@C[:3,:3].T;z=np.full(r.shape[:2],np.inf);idx=np.zeros(z.shape,int)
        with np.errstate(divide='ignore',invalid='ignore'):
            for k,(ax,val) in enumerate([(0,-12),(0,12),(1,-7),(1,7),(2,0),(2,5)]):
                d=(val-o[ax])/r[:,:,ax];good=(d>0)&(d<z);z[good]=d[good];idx[good]=k
            for k,(lo,hi) in enumerate(self.boxes,6):
                lo=np.array(lo);hi=np.array(hi);inv=np.divide(1.,r,out=np.full_like(r,np.inf),where=r!=0);a=(lo-o)*inv;b=(hi-o)*inv;near=np.max(np.minimum(a,b),axis=-1);far=np.min(np.maximum(a,b),axis=-1);hit=(near>0)&(far>=near)&(near<z)&~np.any((r==0)&((o<lo)|(o>hi)),axis=-1);z[hit]=near[hit];idx[hit]=k
        p=o+r*z[:,:,None];im=np.zeros(z.shape,np.uint8)
        for k,t in enumerate(self.textures):
            if k not in idx:continue
            if k in (0,1):a,b=p[:,:,1],p[:,:,2]
            elif k in (2,3):a,b=p[:,:,0],p[:,:,2]
            elif k in (4,5):a,b=p[:,:,0],p[:,:,1]
            elif k==10:a,b=p[:,:,0]+.73*(p[:,:,1]-self.moving_offset),p[:,:,2]+.11*(p[:,:,1]-self.moving_offset)
            else:a,b=p[:,:,0]+.73*p[:,:,1],p[:,:,2]+.11*p[:,:,1]
            m=idx==k;sample=cv2.remap(t,(a*36).astype(np.float32),(b*36).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP);im[m]=sample[m]
        return cv2.cvtColor(im,cv2.COLOR_GRAY2BGR)
def sequence(seed=0,frames=33,condition='clear',rig=Rig()):
    s=Scene(rig,seed)
    for i in range(frames):
        t=i/(frames-1);x=1.6*np.sin(np.pi*t);y=.30*np.sin(2*np.pi*t);a=.10*np.sin(2*np.pi*t);R=np.array([[np.cos(a),-np.sin(a),0],[np.sin(a),np.cos(a),0],[0,0,1]]);T=se3_from_rt(R,np.array([x,y,0.]))
        images={}
        for name in CAMERAS:
            if condition=='front_dropout' and 10<=i<=17 and name.startswith('front'):continue
            if condition=='blackout' and 11<=i<=13:continue
            im=s.image(T,name)
            if condition=='dim':im=(im*.55).astype(np.uint8)
            if condition=='blur':im=cv2.GaussianBlur(im,(3,3),.65)
            images[name]=im
        yield i,i*100000000,images,T

def turning_sequence(seed=80,frames=81,condition='turning',rig=Rig()):
    """Independent 12.6 m closed loop with 360-degree yaw; optional moving box.
    No truth masks or positions are supplied to the estimator.
    """
    s=Scene(rig,seed);static=list(s.boxes);radius=2.
    s.textures.append(np.random.default_rng(seed+918).integers(20,235,(512,512),dtype=np.uint8))
    for i in range(frames):
        theta=2*np.pi*i/(frames-1);x=radius*np.sin(theta);y=radius*(1-np.cos(theta));R=np.array([[np.cos(theta),-np.sin(theta),0],[np.sin(theta),np.cos(theta),0],[0,0,1.]]);T=se3_from_rt(R,np.array([x,y,0.]))
        if condition=='moving_object':
            yy=-1.+5.*i/(frames-1);s.boxes=static+[([4.5,yy,0.],[5.3,yy+.85,1.8])];s.moving_offset=yy
        images={}
        for name in CAMERAS:
            if condition=='turning_dropout' and 28<=i<=38 and name.startswith('front'):continue
            images[name]=s.image(T,name)
        yield i,i*100000000,images,T
