"""User selections, verified against both source directories on import."""
from scan import *
import portraits as ps
import onnxruntime as ort
def prepare():
    opt=ort.SessionOptions();opt.intra_op_num_threads=5
    if not Path('cache/depth.onnx').exists():
        import urllib.request
        urllib.request.urlretrieve('https://huggingface.co/onnx-community/depth-anything-v2-small/resolve/main/onnx/model.onnx','cache/depth.onnx')
    assert hashlib.sha256(Path('cache/depth.onnx').read_bytes()).hexdigest()=='afb6a5c28f3b6bf1618c6e43f02073ef9dfdc70e937502d51603e57b0a1df10c'
    ps.session=ort.InferenceSession('cache/depth.onnx',sess_options=opt,providers=['CPUExecutionProvider'])
    settings=load()['assets']
    results={}
    # Points on a 360-pixel normalized slate. Hand-fit the stepping stone, sleeve and wrist boundaries.
    face={'seat':(122,73,35),'shade':(151,122,64),'hand':(119,69,46),'calm':(143,83,40),'front':(122,88,39),'suit':(114,79,39),'hero':(136,49,24)}
    priority=load('assets/priority.json')
    for key,actor in priority.items():
        tag=key if key!='hero' else 'tower'
        if tag in settings.get('portrait_overrides',{}):
            item=settings['portrait_overrides'][tag]
            path=Path(item['path'])
            custom=cv2.imread(str(path),cv2.IMREAD_UNCHANGED)
            if custom is None or custom.ndim!=3 or custom.shape[2]!=4 or custom.dtype!=np.uint8:
                raise ValueError('Use an 8-bit RGBA PNG with transparent background for '+tag)
            digest=hashlib.sha256(path.read_bytes()).hexdigest()
            results[tag]=ps.produce(tag,path,custom[:,:,:3],custom[:,:,3],item['face'],True,tag+'_'+digest[:14])
            results[tag].update(role=actor['pose'],source_sha256=digest)
            continue
        path=raw/actor['name'];assert hashlib.sha256(path.read_bytes()).hexdigest()==actor['hash']
        im=cv2.imread(str(path));H,W=im.shape[:2];assert (W,H)==(2688,1512)
        m=cv2.resize(cv2.imread(str(raw/(key+'_matte.png')),0),(W,H),interpolation=cv2.INTER_CUBIC)
        def trim(points):
            pts=np.float32(points)*4.2+[785,0];cv2.fillPoly(m,[np.round(pts).astype('int32')],0)
        if key=='seat':
            trim([(147,231),(162,229),(177,227),(184,224),(200,233),(218,202),(260,187),(390,187),(410,360),(116,360),(135,293)])
        if key=='calm':
            trim([(-220,266),(32,266),(38,307),(41,343),(43,360),(-220,360)])
            trim([(218,255),(210,293),(203,334),(200,360),(430,360),(430,255)])
        if key=='hero':
            cv2.fillPoly(m,[np.int32([(1206,1338),(1206,1436),(1218,1446),(1320,1477),(1394,1464),(1390,1430),(1360,1394),(1324,1378),(1306,1321)])],255)
        m[int(H*.76):,int(W*.844):]=0
        m[:,:635]=0;m[:,1865:]=0
        z=(m>103).astype('uint8');_,label,st,_=cv2.connectedComponentsWithStats(z)
        mask=np.uint8(label==(1+np.argmax(st[1:,4])))
        mask=cv2.morphologyEx(mask,cv2.MORPH_CLOSE,np.ones((3,3),'uint8'))
        # Keep true arm openings. Fill small enclosed gaps before feathering, particularly at the neck.
        _,labels,stats,_=cv2.connectedComponentsWithStats(1-mask)
        mask[stats[labels,4]<560]=1
        y,x=np.ogrid[:H,:W];a=cv2.GaussianBlur(mask.astype('f'),(7,7),1.05)
        if key not in ['seat','hero']:
            hem=.975-.016*np.sin((x-800)*.018)-.011*np.cos((x-800)*.007)
            k=np.clip((hem-y/H)/(.116 if key!='shade' else .105),0,1)
            a*=k*k*(3-2*k)
        fx,fy,r=face[key];fx=785+4.2*fx;fy*=4.2
        # Softer local contrast in dense silver shadows, with a much gentler lift outside the face.
        v=cv2.cvtColor(im,cv2.COLOR_BGR2GRAY);smooth=float(np.clip(settings.get('face_smooth_strength',1),0,1));v=cv2.addWeighted(v,1-smooth,cv2.bilateralFilter(v,5,12,2),smooth,0)
        g=v.astype('f')/255
        g=.79*g**.87+.21*cv2.createCLAHE(1.47,(14,9)).apply(v)/255.
        g+=.28*(g-cv2.GaussianBlur(g,(0,0),1.5))
        g+=settings.get("face_lift",.068)*np.exp(-((x-fx)/(4.2*r))**2-((y-fy)/(4.2*r))**2)
        val=np.uint8(np.clip(g*250,0,255))
        results[tag]=ps.produce(tag,path,cv2.merge((val,val,val)),np.uint8(a*255),(fx/W,fy/H,r*4.2/W),True)
        results[tag]['role']=actor['pose']
        results[tag]['source_sha256']=actor['hash']
        print(tag,results[tag]['px'],flush=True)
    save('assets/manifest.json',results)
    canvas=Image.new('RGB',(1400,533),(53,60,72));dr=ImageDraw.Draw(canvas)
    for j,slot in enumerate(results):
        im=Image.open('assets/cutouts/'+slot+'.png');im.thumbnail((198,368));x=200*j+(200-im.width)//2
        canvas.paste(im,(x,18),im);dr.text((j*200+5,0),slot)
        dep=Image.fromarray(np.uint8(np.array(Image.open('assets/depth/'+slot+'.png'))/257));dep=dep.resize(im.size);dep.thumbnail((195,142));canvas.paste(dep,(j*200+(200-dep.width)//2,389),im.getchannel('A').resize(dep.size))
    canvas.save('analysis/relief.jpg',quality=96)
if __name__=='__main__':prepare()

