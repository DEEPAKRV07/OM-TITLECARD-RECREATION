"""Standing posture correction in mesh space. Values are measured in 630 units per standing height."""
import numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import gaussian_filter1d
stations=[305,335,357,375,390,410,440,470,500,540,580,610,630]
# Per-slice shifts X and Y for left and right, followed by medial dividing plane.
data={
'shoulder':(
[0,-1,-4,-8,-9,-8,-3,1,1,-1,-4,-8,-8],
[0,0,3,6,7,9,12,14,8,3,3,3,3],
[0,0,-2,-3,-5,-3,1,3,9,14,22,25,25],
[0,0,-2,-3,-4,-7,-9,-12,-15,-18,-19,-20,-20],23),
'shade':(
[0,0,0,0,3,6,8,10,6,0,-9,-16,-16],
[0,0,1,3,6,10,17,18,12,8,-5,-9,-9],
[0,0,0,1,1,2,4,4,5,9,12,19,19],
[0,0,0,1,2,5,9,5,0,-5,-6,-6,-6],-7),
'calm':(
[0,0,0,-2,-3,-2,-2,1,2,4,4,1,1],
[0,0,0,1,2,5,10,12,8,5,3,0,0],
[0,0,0,0,1,2,6,7,9,15,22,27,27],
[0,0,0,0,0,0,1,-1,-2,-4,-5,-5,-5],-8),
'hand':(
[0,0,0,0,-1,0,-2,1,1,0,2,0,0],
[0,0,0,2,4,9,15,7,4,2,0,0,0],
[0,0,0,0,1,1,2,0,0,4,11,11,11],
[0,0,0,0,0,1,2,-1,-3,-4,-3,-3,-3],25),
'suit':(
[0,0,0,0,0,0,-1,0,0,0,0,-2,-2],
[0,0,0,0,0,3,7,7,3,1,-2,-3,-3],
[0,0,0,0,0,0,0,-1,0,2,3,6,6],
[0,0,0,0,0,2,5,4,1,0,-1,-1,-1],0)}
def damp(a,b,x):
    x=np.clip((x-a)/(b-a),0,1)
    return x*x*(3-2*x)
def align(tag,v,uv):
    if tag not in data:return
    x,y,z=(v*630.).T.copy()
    t=(1-uv[:,1])*680
    a,b,c,d,mid=data[tag]
    def track(shift):
        q=np.arange(681)
        curve=PchipInterpolator(stations,shift)(np.clip(q,305,630))
        return np.interp(t,q,gaussian_filter1d(curve,12))
    r=damp(mid-7,mid+7,x)
    x+=(1-r)*track(a)+r*track(c)
    y+=(1-r)*track(b)+r*track(d)
    if tag=='shoulder':
        # Angle the pelvis and knees as one, and swivel each foot around its own ankle.
        twist=-np.deg2rad(13.)*damp(266,412,t)
        x,y=19+np.cos(twist)*(x-19)-np.sin(twist)*y,np.sin(twist)*(x-19)+np.cos(twist)*y
        twist=-np.deg2rad(10-5*r)*damp(564,641,t)
        px,py=-36+107*r,13-25*r
        x,y=px+np.cos(twist)*(x-px)-np.sin(twist)*(y-py),py+np.sin(twist)*(x-px)+np.cos(twist)*(y-py)
    v[:,:2]=np.column_stack((x,y))/630.

