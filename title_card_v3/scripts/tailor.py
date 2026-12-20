"""Material registration in actor space for the full 3D sculpture build."""
from common import *
import numpy as np,cv2,hashlib
from PIL import Image,ImageDraw
from scipy.ndimage import distance_transform_edt
# On the studio plate, left/right limits at the first matching waist row,
# their positions on the supplied asset, reference and garment hem registration, foot height.
fit={
 'shade':(75,338,.172,.954,42,.854,.406,.053),
 'hand':(438,700,.309,.948,101,.843,.472,.044),
 'calm':(796,1137,.055,.926,106,.832,.486,.045),
 'shoulder':(1240,1477,.342,.842,326,.902,.626,.045),
 'suit':(1642,1903,.166,.858,256,.88,.573,.046)}
def smooth(a,b,s):
    k=np.clip((s-a)/(b-a),0.,1.)
    return k*k*(3.-2.*k)
def pad(g,m):
    iy,ix=distance_transform_edt(~m,return_distances=False,return_indices=True)
    return g[iy,ix]
def reg(tag,meta):
    from scipy.ndimage import binary_fill_holes
    src=cv2.imread('assets/cutouts/'+tag+'.png',-1)
    H,W=src.shape[:2]
    if tag not in fit:
        light=src[:,:,1];mask=src[:,:,3]>94; sx=0;sy=0;factor=1.
    else:
        l,r,u,v,g,y0,factor,feather=fit[tag]
        plate=cv2.imread('assets/atelier/wardrobe.png')
        scale=(v-u)*W/(r-l)
        length=round(H/factor)
        stretch=(length-H*y0-6)/(768-g)
        wide=max(int(W*1.55),round(length*.465))
        sx=(wide-W)//2;sy=0
        # Project the two source materials into the common modeling coordinates. Preserve facial pixels.
        Y,X=np.mgrid[:length,:wide].astype('f')
        U=(X-sx)/W;V=Y/H
        gy=(Y-y0*H)/stretch+g
        gx=(X-sx-W*u)/scale+l
        if tag=='shoulder':
            gx-=24*np.clip((.59-U)/.20,0,1)*np.exp(-((gy-331)/58)**2)
        if tag=='shade':
            gx+=np.clip((gy-50)/150,0,1)*-10.
        B,G,R=cv2.split(plate)
        qa=np.uint8((B.astype('f')-R<58)&(G.astype('f')-R<54))*255
        for key,left,right in [('shade',0,357),('hand',370,755),('calm',760,1160),('shoulder',1170,1565),('suit',1568,1983)]:
            if key==tag:qa[:,:left]=0;qa[:,right:]=0
        grey=cv2.cvtColor(plate,cv2.COLOR_BGR2GRAY)
        grey=pad(grey,qa>0)
        al=cv2.remap(qa,gx,gy,cv2.INTER_LINEAR)/255.
        gl=cv2.remap(grey,gx,gy,cv2.INTER_CUBIC).astype('f')
        gu=cv2.copyMakeBorder(src[:,:,1],sy,length-H-sy,sx,wide-W-sx,cv2.BORDER_CONSTANT)
        au=cv2.copyMakeBorder(src[:,:,3],sy,length-H-sy,sx,wide-W-sx,cv2.BORDER_CONSTANT)/255.
        # Match the finish at the waist. Keep the original forearm and jacket hem over the handoff.
        where=y0+.011*np.sin(U*18.)+.006*np.cos(U*31.)
        if tag=='shade':where+=.084*smooth(.34,.16,U)
        if tag=='shoulder':where+=.017*np.exp(-((U-.51)/.22)**2)
        w=smooth(where-feather,where+feather,V)
        w=np.minimum(w,smooth(21,36,gy))
        if tag=='shade':
            w=np.where((U<.22)&(V<.98),w*1.,w)
        al=np.where(gy<21,0.,al)
        # Consistent film silver on both fabrics.
        gl=np.minimum(251,gl*{'shade':.85,'hand':.95,'calm':.91,'shoulder':.93,'suit':.90}[tag]+3)
        blend=au*(1-w)+al*w
        # Conserve the silhouette at the change of material.
        mask=blend>.42
        light=np.uint8(np.clip((gu*au*(1-w)+gl*al*w)/np.maximum(.01,blend),0,255))
    # Remove disconnected matte fragments prior to voxelization.
    _,label,st,_=cv2.connectedComponentsWithStats(mask.astype('uint8'))
    mask=label==(1+np.argmax(st[1:,4]))
    y,x=np.nonzero(mask);i0,i1=max(0,x.min()-6),min(mask.shape[1],x.max()+7)
    us=sx-i0;w=int(i1-i0)
    mask=mask[:,i0:i1].copy();light=light[:,i0:i1].copy()
    light=pad(light,mask)
    tagpath='assets/atelier/'+tag
    cv2.imwrite(tagpath+'_silver.png',light)
    cv2.imwrite(tagpath+'_silhouette.png',mask.astype('uint8')*255)
    h=len(mask)
    info=dict(meta)
    info.update(uv=[(us+meta['uv'][0]*W)/w,meta['uv'][1]*H/h],origin=[int(us),0],upper=[W,H],size=[w,h],aspect=w/h,upper_height=H/h)
    return info
def run():
    info=load('assets/manifest.json')
    fitted={}
    for name,meta in info.items():
        print('register',name,flush=True)
        fitted[name]=reg(name,meta)
    save('assets/atelier/registration.json',fitted)
    proof()
def proof():
    tags=['shade','hand','calm','shoulder','suit','seat','tower']
    width=1850;canvas=Image.new('RGB',(width,722),(42,50,59));dr=ImageDraw.Draw(canvas)
    x=3
    for j,t in enumerate(tags):
        n=Image.open('assets/atelier/'+t+'_silver.png');m=Image.open('assets/atelier/'+t+'_silhouette.png')
        h=680 if j!=5 else 473
        w=round(h*n.width/n.height)
        canvas.paste(n.resize((w,h),Image.Resampling.LANCZOS),(x,709-h),m.resize((w,h),Image.Resampling.LANCZOS))
        dr.text((x,2),t);x+=w+12
    canvas.crop((0,0,x,722)).save('cache/unfitted_materials.jpg',quality=95)
if __name__=='__main__':run()
