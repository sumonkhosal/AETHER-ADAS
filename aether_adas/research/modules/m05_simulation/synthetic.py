"""Independent analytic stereo scene generator; no CARLA and no real map claims."""
from pathlib import Path
import numpy as np
import cv2
from .recording import Rig, Writer, Observation
from ...core import se3_from_rt

class Scene:
    def __init__(self,rig,seed):
        self.rig=rig; self.rng=np.random.default_rng(seed)
        self.textures=[self.rng.integers(30,230,(512,512),dtype=np.uint8) for _ in range(5)]
        self.textures=[cv2.GaussianBlur(t,(3,3),.55) for t in self.textures]
        self.boxes=[(np.array([6.5,-1.7,0.]),np.array([9.,-.3,1.5])),(np.array([10.,1.4,0.]),np.array([13.,3.1,2.])),(np.array([17.,-3.,0.]),np.array([20.,-1.6,2.4]))]
        self.boxes=[(a+np.array([self.rng.uniform(-.5,.5),0,0]),b+np.array([0,0,0])) for a,b in self.boxes]
    def render(self,side,x):
        rig=self.rig; u,v=np.meshgrid(np.arange(rig.width),np.arange(rig.height)); K=rig.K
        ray=np.stack([np.ones_like(u),-(u-K[0,2])/K[0,0],-(v-K[1,2])/K[1,1]],axis=-1).astype(float)
        origin=rig.T_base_cam(side)[:3,3]+[x,0,0]
        with np.errstate(divide='ignore',invalid='ignore'):
            ground=-origin[2]/ray[:,:,2]; ground=np.where(ground>0,ground,np.inf)
            wall=np.full(ground.shape,25-origin[0]); z=np.minimum(ground,wall); surf=np.where(ground<wall,0,1)
            for i,(lo,hi) in enumerate(self.boxes,2):
                inv=np.divide(1.,ray,out=np.full_like(ray,np.inf),where=ray!=0)
                aa=(lo-origin)*inv; bb=(hi-origin)*inv
                near=np.max(np.minimum(aa,bb),axis=-1); far=np.min(np.maximum(aa,bb),axis=-1)
                # parallel rays outside slab must miss
                bad=np.any((ray==0)&((origin<lo)|(origin>hi)),axis=-1)
                hit=(~bad)&(near>0)&(far>=near)&(near<z)
                z=np.where(hit,near,z); surf=np.where(hit,i,surf)
        p=origin+ray*z[:,:,None]; img=np.zeros(z.shape,np.uint8)
        for i,texture in enumerate(self.textures):
            # world-fixed texture; distinct ground/wall/obstacle textures, no projection from GT inside estimator
            a=p[:,:,0] if i==0 else p[:,:,1]+p[:,:,0]*.37
            b=p[:,:,1] if i==0 else p[:,:,2]
            val=cv2.remap(texture,(a*32).astype(np.float32),(b*32).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP)
            img[surf==i]=val[surf==i]
        return cv2.cvtColor(img,cv2.COLOR_GRAY2BGR),z.astype(np.float32)

def generate(path,seed=42,frames=12,condition='clear',rig=Rig()):
    if condition not in ('clear','dim','blur','blackout'): raise ValueError('unknown condition')
    if type(frames) is not int or not 2<=frames<=500: raise ValueError('frames out of range')
    scene=Scene(rig,seed); writer=Writer(path,rig,'synthetic_analytic',f'synthetic-{seed}-{condition}',{'seed':seed,'condition':condition,'dt_ns':100000000,'route':'synthetic short straight segment, not Hannover'})
    for i in range(frames):
        x=i*.09; left,z=scene.render('left',x); right,_=scene.render('right',x)
        if condition=='dim': left=(left*.45).astype(np.uint8); right=(right*.45).astype(np.uint8)
        if condition=='blur': left=cv2.GaussianBlur(left,(3,3),.7); right=cv2.GaussianBlur(right,(3,3),.7)
        if condition=='blackout' and i>=frames//2: left[:]=0; right[:]=0
        stamp=i*100000000; T=se3_from_rt(np.eye(3),np.array([x,0.,0.]))
        writer.append(i,stamp,Observation(i,stamp,left,right),{'axial_depth_m':z,'T_world_base':T})
    writer.finish(); return Path(path)
