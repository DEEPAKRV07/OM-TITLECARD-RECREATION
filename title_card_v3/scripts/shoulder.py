"""Register the approved shoulder-pose artwork and cache its contour and monocular depth."""
from common import *
import numpy as np,cv2,hashlib
import onnxruntime as rt
def register():
    f=Path('assets/raw/Gemini_Generated_Image_c8722430357cd15f.png')
    im=cv2.imread(str(f));h,w=im.shape[:2];sh=hashlib.sha256(f.read_bytes()).hexdigest()
    opt=rt.SessionOptions();opt.intra_op_num_threads=5
    model=rt.InferenceSession('cache/isnet.onnx',sess_options=opt,providers=['CPUExecutionProvider'])
    inp=cv2.resize(im,(1024,1024),interpolation=cv2.INTER_AREA)[:,:,::-1].astype('f')/255-.5
    m=model.run(None,{model.get_inputs()[0].name:inp.transpose(2,0,1)[None]})[0].squeeze()
    del model
    m=cv2.resize(m,(w,h))
    m=((m-m.min())/np.ptp(m)>.38).astype('uint8')
    m[:,:931]=m[:,1830:]=0
    m[1492:]=0
    m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((4,4),'uint8'))
    _,labels,st,_=cv2.connectedComponentsWithStats(m)
    m=np.uint8(labels==1+np.argmax(st[1:,4]))
    _,l,st,_=cv2.connectedComponentsWithStats(1-m)
    m[st[l,4]<275]=1
    box=[945,109,1825,1505];crop=np.s_[109:1505,945:1825]
    mask=cv2.GaussianBlur(m.astype('f'),(7,7),1.11)
    gray=cv2.cvtColor(im,cv2.COLOR_BGR2GRAY)
    v=cv2.bilateralFilter(gray,5,12,2)
    g=.76*(v.astype('f')/255)**.83+.24*cv2.createCLAHE(1.56,(14,9)).apply(v)/255
    g+=.29*(g-cv2.GaussianBlur(g,(0,0),1.5))
    y,x=np.ogrid[:h,:w];g+=.077*np.exp(-((x-1304)/150)**2-((y-358)/154)**2)
    tone=np.uint8(np.clip(g*250,0,255))
    cv2.imwrite('assets/cutouts/shoulder.png',np.dstack([tone,tone,tone,np.uint8(mask*255)])[crop])
    model=rt.InferenceSession('cache/depth.onnx',sess_options=opt,providers=['CPUExecutionProvider'])
    img=cv2.resize(im,(644,364),interpolation=cv2.INTER_AREA)[:,:,::-1]/255.
    inp=(img-[.485,.456,.406])/[.229,.224,.225]
    depth=model.run(None,{'pixel_values':np.array([inp.transpose(2,0,1)],dtype='f')})[0][0]
    d=cv2.resize(depth,(w,h),interpolation=cv2.INTER_CUBIC)
    lo,hi=np.percentile(d[m>0],[2,99]);d=np.clip((d-lo)/(hi-lo),0,1)
    cv2.imwrite('assets/depth/shoulder.png',np.uint16(cv2.GaussianBlur(d[crop],(0,0),4)*65535))
    meta=load('assets/manifest.json')
    meta.pop('front',None)
    meta['shoulder']=dict(source=f.name,uv=[.403,.176],radius=.174,aspect=880/1396,px=[880,1396],crop=box,role='sunglasses and shoulder pose',source_sha256=sh)
    save('assets/manifest.json',meta)
if __name__=='__main__':register()
