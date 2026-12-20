"""Bind the supplied portrait luminance to the facial region of the sculpture's UV material."""
from common import *
from stance import damp
import numpy as np, cv2
limits={'seat':(.236,.327),'shade':(.214,.291),'hand':(.155,.24),'suit':(.152,.234),'calm':(.151,.225),'shoulder':(.177,.25),'tower':(.145,.22)}
def register(tag,tex,source=None):
    info=load('assets/atelier/registration.json')[tag]
    h,tw=tex.shape;w=tw//2
    x,y=info['crop'][:2];x-=info['origin'][0];y-=info['origin'][1]
    a,b=limits[tag]
    height=int(np.ceil(h*b))
    yy,xx=np.mgrid[:height,:w]
    full=cv2.imread(source or 'assets/raw/'+info['source'],cv2.IMREAD_GRAYSCALE)
    raw=full[yy+y,xx+x].astype('f')
    # Blend by distance to the nearest true contour so no extrapolated rim streaks enter the surface.
    mask=cv2.imread('assets/atelier/'+tag+'_silhouette.png',0)[:height]>110
    dist=cv2.distanceTransform(mask.astype('uint8'),cv2.DIST_L2,5)
    original=tex[:height,:w].astype('f')
    roll=1.-damp(a,b,yy/h)
    if tag=='shoulder':
        # Keep highlight continuity below the ear lobe where the hard rim meets the neck.
        raw*=1.-.29*np.exp(-((xx-460)/33)**2-((yy-366)/56)**2)
    value=original*(1-roll)+roll*raw
    value=value*damp(0.,.0045*h,dist)+(1.-damp(0.,.0045*h,dist))*cv2.GaussianBlur(value,(0,0),.004*h)
    value=44+(value-44)*(.27+.73*damp(0.,.005*h,dist))
    tex[:height,:w]=np.uint8(np.clip(value,0,255))
    return tex
if __name__=='__main__':
    for tag in limits:
        p='assets/meshes/'+tag+'.png'
        src=Path('cache/'+tag+'_unsilvered.png')
        if not src.exists():shutil.copy2(p,src)
        tex=cv2.imread(str(src),0)
        cv2.imwrite(p,register(tag,tex))
