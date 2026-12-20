from common import *
from PIL import Image, ImageDraw, ImageFont, ImageOps
import numpy as np,cv2,zipfile,hashlib
raw=P/'assets/raw'
def scan():
    files={}
    for i,f in enumerate(sorted(raw.glob('*.jpeg')),1):
        files[f.name]=dict(id=i,hash=hashlib.sha256(f.read_bytes()).hexdigest())
    save('cache/scan.json',files)
    return files
def mattes(files):
    import onnxruntime as ort,urllib.request
    model=Path('cache/isnet.onnx')
    if not model.exists():urllib.request.urlretrieve('https://github.com/danielgatis/rembg/releases/download/v0.0.0/isnet-general-use.onnx',model)
    assert hashlib.md5(model.read_bytes()).hexdigest()=='fc16ebd8b0c10d971d3513d564d01e29'
    opt=ort.SessionOptions();opt.intra_op_num_threads=5
    session=ort.InferenceSession(str(model),sess_options=opt,providers=['CPUExecutionProvider'])
    for f,v in files.items():
        path=Path('cache',v['hash'][:16]+'.png')
        if path.exists() or v['id'] not in [1,2,3,5,6,8,11,12,13,16]:continue
        im=cv2.imread(str(raw/f))
        inp=cv2.resize(im,(1024,1024),interpolation=cv2.INTER_AREA)[:,:,::-1].astype('f')/255-.5
        out=session.run(None,{session.get_inputs()[0].name:inp.transpose(2,0,1)[None]})[0].squeeze()
        print(f,out.shape,out.min(),out.max(),flush=True)
        cv2.imwrite(str(path),np.uint8(255*(out-out.min())/np.ptp(out)))
if __name__=='__main__':mattes(scan())

