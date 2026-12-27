"""Pure-pursuit + longitudinal stop controller for a kinematic simulator fixture.
Route is supplied in the same fixed map frame as the sensor estimate.
No external actuator API. No probability or real-world safety claim.
"""
from dataclasses import dataclass
import numpy as np
from ...core import validate_timestamp_ns
from ...core.safety import SimulationOnlyGate

@dataclass(frozen=True)
class NavObservation:
    stamp_ns:int
    xy_m:tuple
    yaw_rad:float
    speed_mps:float
    clearance_m:float|None
    valid:bool=True
    frame:str='fixture_map'
    def __post_init__(self):
        validate_timestamp_ns(self.stamp_ns,allow_negative=False)
        if len(self.xy_m)!=2 or not np.isfinite([*self.xy_m,self.yaw_rad,self.speed_mps]).all() or self.speed_mps<0 or type(self.valid)!=bool:raise ValueError('invalid state')
        if self.clearance_m is not None and (not np.isfinite(self.clearance_m) or self.clearance_m<0):raise ValueError('invalid clearance')

@dataclass(frozen=True)
class NavCommand:
    steering_rad:float
    acceleration_mps2:float
    reason:str
    target_speed_mps:float
    simulation_only:bool=True

class RouteFollower:
    def __init__(self,context,route,*,wheelbase_m=2.7,frame='fixture_map',max_speed_mps=3.):
        SimulationOnlyGate.require_simulation(context);self.ctx=context;self.route=np.asarray(route,float).copy();self.L=wheelbase_m;self.frame=frame;self.last_stamp=None;self.index=0;self.blocked=False;self.max_speed=float(max_speed_mps)
        if self.route.ndim!=2 or self.route.shape[1]!=2 or len(self.route)<2 or not np.isfinite(self.route).all() or not np.isfinite(wheelbase_m) or wheelbase_m<=0 or not np.isfinite(self.max_speed) or not 0<self.max_speed<=3. or np.any(np.linalg.norm(np.diff(self.route,axis=0),axis=1)<1e-6):raise ValueError('invalid route')
        self.arc=np.r_[0,np.cumsum(np.linalg.norm(np.diff(self.route,axis=0),axis=1))]
    def step(self,o):
        SimulationOnlyGate.require_simulation(self.ctx)
        if self.last_stamp is not None and (o.stamp_ns<=self.last_stamp or o.stamp_ns-self.last_stamp>300_000_000):return NavCommand(0.,-3.,'STALE_OR_OUT_OF_ORDER',0.)
        self.last_stamp=o.stamp_ns
        if not o.valid or o.frame!=self.frame or o.clearance_m is None:return NavCommand(0.,-3.,'UNKNOWN_OBSERVATION',0.)
        pos=np.asarray(o.xy_m);i=self.index+int(np.argmin(np.linalg.norm(self.route[self.index: min(len(self.route),self.index+40)]-pos,axis=1)));self.index=i
        if np.linalg.norm(self.route[i]-pos)>2.0:return NavCommand(0.,-3.,'OFF_ROUTE',0.)
        remaining=max(0.,self.arc[-1]-self.arc[i]);lookahead=max(2.,1.5+.7*o.speed_mps);j=min(len(self.route)-1,int(np.searchsorted(self.arc,self.arc[i]+lookahead)));d=self.route[j]-pos
        lateral=-np.sin(o.yaw_rad)*d[0]+np.cos(o.yaw_rad)*d[1];steer=float(np.clip(np.arctan2(2*self.L*lateral,max(float(d@d),.1)),-.45,.45))
        # Conservative fixture-only cap, no certified braking model.
        # Hysteresis prevents noise-driven creep at a stopped obstacle.
        if o.clearance_m<=3.5:self.blocked=True
        elif o.clearance_m>=4.5:self.blocked=False
        target=min(self.max_speed,np.sqrt(2*1.5*max(0.,remaining-.35)),np.sqrt(2*1.5*max(0.,o.clearance_m-3.5)))
        if self.blocked:target=0.
        if remaining<.4:return NavCommand(steer,-3.,'GOAL_STOP',0.)
        acc=float(np.clip(2*(target-o.speed_mps),-3.,1.5))
        return NavCommand(steer,acc,'OBSTACLE_LIMIT' if target<min(self.max_speed,np.sqrt(2*1.5*max(0.,remaining-.35))) else 'ROUTE_FOLLOW',float(target))
