from common import *
from PIL import Image, ImageDraw, ImageFont, ImageOps
import numpy as np,cv2,zipfile,hashlib
raw=P/'assets/raw'
def scan():
    files={}
    z=Path('OM-TITLE-CARD-IMAGES.zip')
    z=next((d/z for d in [P.parent,Path.home()/'Downloads',P] if (d/z).exists()),None)
    if z:
        with zipfile.ZipFile(z) as zf:
            for n in zf.namelist():
                f=raw/Path(n).name
                if f.suffix.lower() in ('.png','.jpg','.jpeg','.webp') and not f.exists():f.write_bytes(zf.read(n))
    for f in P.parent.glob('*.png'):
        if not (raw/f.name).exists():shutil.copy2(f,raw/f.name)
    fs=sorted([f for f in raw.iterdir() if f.suffix.lower() in ['.jpg','.png','.jpeg','.webp']])
    sheet=Image.new('RGB',(3*460,318*((len(fs)+2)//3)),(26,26,31)); dr=ImageDraw.Draw(sheet)
    font=ImageFont.load_default(size=14)
    for i,f in enumerate(fs):
        im=Image.open(f).convert('RGB')
        x=i%3*460;y=i//3*318
        im2=ImageOps.contain(im,(454,254));sheet.paste(im2,(x+(454-im2.width)//2,y))
        tone=np.array(im.convert('L').resize((10,9)));bits=np.packbits(tone[:,1:]>tone[:,:-1]).tobytes().hex()
        hist=np.histogram(im.convert('L'),bins=100,range=(0,256))[0]
        for k,v in enumerate(hist):dr.line((x+227+2*k,y+307,x+227+2*k,y+307-30*(v/max(hist))**.4),fill='#d5b791')
        dr.text((x+4,y+256),f'{i+1:02}   {f.name}',font=font)
        dr.text((x+4,y+282),f'{im.width} x {im.height}    {im.width/im.height:.3f}',font=font)
        files[f.name]=dict(id=i+1,size=im.size,dhash=bits,hash=hashlib.sha256(f.read_bytes()).hexdigest())
    sheet.save('assets/qa/raw_contact_sheet.png')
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
        if path.exists(): continue
        im=cv2.imread(str(raw/f))
        inp=cv2.resize(im,(1024,1024),interpolation=cv2.INTER_AREA)[:,:,::-1].astype('f')/255-.5
        out=session.run(None,{session.get_inputs()[0].name:inp.transpose(2,0,1)[None]})[0].squeeze()
        print(f,out.shape,out.min(),out.max(),flush=True)
        cv2.imwrite(str(path),np.uint8(255*(out-out.min())/np.ptp(out)))
if __name__=='__main__':mattes(scan())

