from common import *
import numpy as np, cv2, math
from PIL import Image, ImageFilter
def weather():
    rng=np.random.default_rng(625);N=2048
    y,x=np.mgrid[0:N,0:N].astype('f')
    def noise(m=6,gain=.56):
        res=0
        for i in range(9):
            n=m*2**i
            r=rng.standard_normal((n,n),dtype='f')
            res=res+cv2.remap(r,x*n/N,y*n/N,cv2.INTER_CUBIC,borderMode=cv2.BORDER_WRAP)*gain**i
        return res
    a,b=noise(5),noise(6)
    def warp(r,n):
        return cv2.remap(r,x+n*a,y+n*b,cv2.INTER_CUBIC,borderMode=cv2.BORDER_WRAP)
    tex=noise(9,.61);vol=warp(tex,58)
    ridge=warp(abs(noise(8,.62)),39)
    billow=.32*vol+.69*warp(noise(10,.56),21)-.31*ridge+.29*noise(4,.5)
    grain=noise(14,.74)
    col=np.stack([billow,a,grain],axis=-1)
    Image.fromarray(np.uint8(np.clip(126+col*44,0,255))).save('assets/fx/turbulence.png')
    for i in range(2):
        v=np.exp(-((y/N-.5)*5)**2-((x/N-.5)*3.4)**2)*np.clip((billow if i else vol)*.28+.44,0,1)
        im=Image.new('RGBA',(N,N),(189,199,222));im.putalpha(Image.fromarray(np.uint8(82*v)));im.resize((1536,512)).save(f'assets/fx/veil{i}.png')
    for i in range(3):
        paths=[]
        def arc(a,b,size,depth=0):
            a,b=np.array(a),np.array(b)
            chain=[a,b]
            for j in range(7-depth):
                tmp=[chain[0]]
                for p,q in zip(chain,chain[1:]):
                    mid=(p+q)/2+rng.normal(0,np.linalg.norm(q-p)*.135,2)
                    tmp.extend((mid,q))
                chain=tmp
            paths.append([size,np.array(chain).tolist()])
            if depth<2:
                for j in range(9 if depth==0 else 4):
                    p=chain[int(rng.uniform(.05,.88)*len(chain))]
                    end=p+(b-a)*rng.uniform(.12,.42)+rng.normal(0,np.linalg.norm(b-a)*.14,2)
                    arc(p,end,size*.42,depth+1)
        if i==0:arc((.64,-.05),(.76,.67),1.35);arc((.74,.34),(1,.17),.6)
        else:
            arc((.38 if i==1 else .6,-.04),(.0 if i==1 else 1,.45),1.2)
            arc((.72 if i==1 else .28,-.04),(.94 if i==1 else .07,.4),.94)
            arc((.83 if i==1 else .25,.25),(.74 if i==1 else .32,.67),.72)
        save(f'assets/fx/arc{i}.json',paths)
        img=np.zeros((1632,3840),np.uint8)
        for size,pts in paths:
            cv2.polylines(img,[np.int32(np.array(pts)*[3840,1632])],False,min(255,int(350*size)),max(1,int(2.6*size)),cv2.LINE_AA)
        a=Image.fromarray(img)
        Image.merge('RGB',(a,a.filter(ImageFilter.GaussianBlur(6)),a.filter(ImageFilter.GaussianBlur(40)))).save(f'assets/fx/bolt{i}.png')
if __name__=='__main__':weather()

