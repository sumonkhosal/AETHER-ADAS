"""M13 planar fusion development baseline for independent fixture measurements.
Not the canonical F00 15-state EgoState. Does not accept covariance-free SLAM.
"""
import numpy as np
from ...core import validate_timestamp_ns

def wrap(a):return (a+np.pi)%(2*np.pi)-np.pi

class PlanarEgoFilter:
    def __init__(self):self.x=None;self.P=None;self.stamp=None;self.last_pose=None;self.reacquire=None
    def step(self,stamp_ns,*,pose=None,pose_cov=None,speed=None,speed_var=None,gyro=None,gyro_var=None,independent=True):
        validate_timestamp_ns(stamp_ns,allow_negative=False)
        if independent is not True:raise ValueError('unknown measurement correlation')
        if self.stamp is not None and not 0<stamp_ns-self.stamp<=500_000_000:raise ValueError('invalid time gap')
        if pose is not None:
            z=np.asarray(pose,float);R=np.asarray(pose_cov,float)
            if z.shape!=(3,) or R.shape!=(3,3) or not np.isfinite(z).all() or not np.isfinite(R).all() or not np.allclose(R,R.T) or np.linalg.eigvalsh(R).min()<=0:raise ValueError('pose requires positive definite covariance')
        for val,var in [(speed,speed_var),(gyro,gyro_var)]:
            if val is not None and (var is None or not np.isfinite([val,var]).all() or var<=0):raise ValueError('invalid scalar measurement')
        if self.x is None:
            if pose is None:return None
            self.x=np.r_[z,0.,0.];self.P=np.zeros((5,5));self.P[:3,:3]=R;self.P[3:,3:]=np.diag([4.,1.]);self.last_pose=stamp_ns;pose=None
        else:
            dt=(stamp_ns-self.stamp)/1e9;x=self.x;th=x[2]+.5*x[4]*dt;v=x[3];c,s=np.cos(th),np.sin(th);F=np.eye(5);F[0,2]=-v*dt*s;F[1,2]=v*dt*c;F[0,3]=dt*c;F[1,3]=dt*s;F[0,4]=-.5*v*dt*dt*s;F[1,4]=.5*v*dt*dt*c;F[2,4]=dt;x[:2]+=v*dt*np.array([c,s]);x[2]=wrap(x[2]+x[4]*dt);self.P=F@self.P@F.T+np.diag([.01,.01,.001,1.5,.15])*dt
        self.stamp=stamp_ns;nis={}
        def update(z,H,R,name,angle=False):
            e=np.asarray(z)-H@self.x
            if angle:e[2]=wrap(e[2])
            P=self.P;S=H@P@H.T+R;d=float(e@np.linalg.solve(S,e));nis[name]=d
            if d>(16.27 if len(e)==3 else 10.83):return False
            K=np.linalg.solve(S,H@P).T;A=np.eye(5)-K@H;self.x+=K@e;self.x[2]=wrap(self.x[2]);self.P=A@P@A.T+K@R@K.T;self.P=(self.P+self.P.T)*.5;return True
        if pose is not None:
            if update(z,np.eye(5)[:3],R,'pose',True):self.last_pose=stamp_ns;self.reacquire=None
            elif stamp_ns-self.last_pose>500_000_000 and speed is not None and abs(speed)<.25 and gyro is not None and abs(gyro)<.1:
                # Explicit fixture-only stationary reset: two independent consecutive
                # position measurements consistent within the declared noise bound.
                if self.reacquire is not None and stamp_ns-self.reacquire[0]<=200_000_000 and np.linalg.norm(z[:2]-self.reacquire[1][:2])<.35 and abs(wrap(z[2]-self.reacquire[1][2]))<.1:
                    self.x=np.r_[z,speed,gyro];self.P=np.zeros((5,5));self.P[:3,:3]=R;self.P[3:,3:]=np.diag([speed_var,gyro_var]);self.last_pose=stamp_ns;self.reacquire=None;nis['stationary_reset']=True
                else:self.reacquire=(stamp_ns,z.copy())
        if speed is not None:update([speed],np.eye(5)[3:4],np.array([[speed_var]]),'speed')
        if gyro is not None:update([gyro],np.eye(5)[4:5],np.array([[gyro_var]]),'gyro')
        return {'state':self.x.copy(),'covariance':self.P.copy(),'valid':stamp_ns-self.last_pose<=500_000_000,'nis':nis,'calibrated':False,'frame':'fixture_map'}
