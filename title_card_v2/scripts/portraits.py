from common import *
import cv2,numpy as np
from scipy.ndimage import distance_transform_edt
def depth(im,tag):
    f=Path(f'cache/pred_{tag}.npy')
    if f.exists():return np.load(f)
    H,W=im.shape[:2]
    scale=644/max(H,W);sz=tuple(max(14,round(scale*k/14)*14)for k in (W,H))
    img=cv2.resize(im,sz,interpolation=cv2.INTER_AREA)[:,:,::-1]/255.
    inp=(img-[.485,.456,.406])/[.229,.224,.225]
    vals=session.run(None,{'pixel_values':np.array([inp.transpose(2,0,1)],dtype='f')})[0][0]
    vals=cv2.resize(vals,(W,H),interpolation=cv2.INTER_CUBIC)
    np.save(f,vals);return vals
def produce(i,f,im,alpha,face,already=True,cache_tag=None):
    h,w=alpha.shape
    m=cv2.morphologyEx((alpha>116).astype('uint8'),cv2.MORPH_CLOSE,np.ones((3,3),'uint8'))
    _,l,st,_=cv2.connectedComponentsWithStats(m)
    m=(l==1+np.argmax(st[1:,4])).astype('uint8')
    a=alpha/255.
    x,y,r,s=cv2.boundingRect(m);x0=max(x-8,0);y0=max(y-8,0);x1=min(x+r+8,w);y1=min(y+s+8,h)
    box=np.s_[y0:y1,x0:x1]
    fx,fy,radius=face[0]*w-x0,face[1]*h-y0,face[2]*w
    # A full-size crop and repeated-edge fill prevent black fringes on a tilted surface.
    d=depth(im,cache_tag or i)[box];mask=m[box]!=0;a=a[box].astype('f');portrait=im[box];h,w=mask.shape
    iy,ix=distance_transform_edt(~mask,return_indices=True,return_distances=False)
    d=d[iy,ix]
    p1,p99=np.percentile(d[mask],[2,98]);d=np.clip((d-p1)/max(p99-p1,.001),0,1)
    def blur(im,s):return cv2.GaussianBlur(im,(0,0),s)
    # Retain only smooth, reliable relief from inferred single-view depth. Silhouette curvature
    # rounds the limbs and cloth even when monocular estimates saturate.
    distance=cv2.distanceTransform(mask.astype('uint8'),cv2.DIST_L2,5)
    roundness=np.sqrt(np.clip(1-(1-np.minimum(1,distance/(radius*.55)))**2,0,1))
    v,u=np.ogrid[:h,:w];face_mask=np.exp(-((v-fy)/(.84*radius))**2-((u-fx)/(.73*radius))**2).astype('f')
    depth_map=.57*blur(d,max(2.,h*.006))+.24*blur(roundness,max(2.,h*.004))+.09*face_mask
    depth_map+=np.clip((blur(d,1.8)-blur(d,radius*.18))*.35,-.035,.035)
    grey=cv2.cvtColor(portrait,cv2.COLOR_BGR2GRAY)
    raw=grey[iy,ix].astype('f')/255
    g=raw
    g8=np.uint8(g*255)
    rgba=np.dstack([g8,g8,g8,np.uint8(a*255)])
    cv2.imwrite('assets/cutouts/'+i+'.png',rgba)
    cv2.imwrite('assets/depth/'+i+'.png',np.uint16(np.clip(depth_map,0,1)*65535))
    return dict(source=f.name,uv=[fx/w,fy/h],radius=radius/w,aspect=w/h,px=[w,h],crop=[x0,y0,x1,y1])
