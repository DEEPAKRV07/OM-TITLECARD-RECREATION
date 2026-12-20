"""Fit facial coordinates to the oblique camera at each portrait beat. Static mesh, no look-at."""
import numpy as np
from scipy.sparse import coo_matrix
from stance import damp

# Camera center in local sculpture space, neutral cheek plane, end of jaw blend, feature radius.
portrait={
'seat':(-.116,-2.043,.634,-.134,.226,.33),
'shade':(.218,-2.074,.621,-.119,.225,.33),
'hand':(.103,-1.467,.587,-.067,.151,.246),
'suit':(-.242,-1.446,.643,-.062,.162,.262),
'calm':(.287,-1.702,.573,-.072,.149,.246),
'shoulder':(-.008,-1.535,.635,-.072,.178,.274),
'tower':(-.017,-1.191,.738,-.025,.144,.227)}
def finish(tag,v,uv,tri,rev):
    cx,cy,cz,ref,mouth,collar=portrait[tag]
    t=1.-uv[:,1]
    f=1.-damp(mouth,collar,t)
    ancient=v[:,1].copy()
    focus=2.75 if tag=='seat' else 1.33 if tag=='tower' else 2.24
    zref=.745 if tag=='tower' else .66
    # Fair the depth of the part of the head seen in raking light. Preserve the edge and facial landmarks.
    ii=np.concatenate([tri[:,0],tri[:,1],tri[:,2]])
    jj=np.concatenate([tri[:,1],tri[:,2],tri[:,0]])
    m=coo_matrix((np.ones(len(ii)),(ii,jj)),shape=(len(v),len(v))).tocsr()
    count=np.maximum(1,np.asarray(m.sum(1)).ravel())
    y=ancient.copy()
    for i in range(9):
        y+=.58*(m@y/count-y)
    v[:,1]+=f*(y-ancient)*(.9 if tag in ['suit','shoulder'] else .52)
    if tag=='shoulder':
        # Torso stays aligned to the original artwork. Maintain the planted lower-body orientation.
        a=-np.deg2rad(10.)*damp(.285,.55,t)
        vx,vy=v[:,0].copy(),v[:,1].copy()
        v[:,0]=np.cos(a)*vx-np.sin(a)*vy
        v[:,1]=np.sin(a)*vx+np.cos(a)*vy
    x,y,z=v.T
    # Place each row on its local camera ray through the registered landmark.
    # Keep the rear skull curved away from the primary UV chart.
    amount=f*(1-damp(ref+.035,ref+.116,y))
    # Ease away before the reverse chart so the head retains the original profile in side light.
    amount*=1.-.57*damp(ref+.025,ref+.097,y)
    if tag=='tower':amount*=.76
    k=(1+ref*.78/focus)/(1+ancient*.78/focus)
    qx=x*k
    qz=(z-zref)*k+zref
    if tag=='shoulder':
        qx=-.039+(qx+.039)*1.038
        qz=.893+(qz-.893)*1.015
    coeff=(y-ref)/(ref-cy)
    v[:,0]+=amount*(qx+(qx-cx)*coeff-x)
    v[:,2]+=amount*(qz+(qz-cz)*coeff-z)
    # Move the seam behind the temple and jaw. Keep the field of the glasses continuous.
    pass_to_rear=(t[tri].mean(1)<mouth+.019)&(y[tri].mean(1)<ref+.09)
    rev[pass_to_rear]=False

