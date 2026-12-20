"""Review images sampled from the actual 4K take, plus prior V2 and source materials."""
from common import *
from cast import font
import numpy as np,cv2
from PIL import Image,ImageDraw
names={'shade':'Adjusting the glasses','seat':'Seated blazer','hand':'Hand behind neck','suit':'Blazer in profile','calm':'Relaxed stance','shoulder':'Over the shoulder','tower':'Hero on the ridge'}
frames=[564,588,720,870,990,1080,1344]
def frame(n,final):
    if not final:
        return Image.open('cache/inspect_%05d.png'%n).convert('RGB')
    path='output/final/title_card_4k_master.mp4'
    cap=cv2.VideoCapture(path);cap.set(1,n);ok,im=cap.read();cap.release()
    assert ok
    return Image.fromarray(im[:,:,::-1])
def faces(final):
    info=load('assets/atelier/registration.json')
    faces=load('analysis/face_samples.json')
    rail=np.loadtxt('analysis/camera.csv',delimiter=',')
    cfg=load()
    cast={v[0]:v[1:] for v in cfg['assets']['cast']};cast['tower']=[.19,89,12.27,11.6,1]
    board=Image.new('RGB',(7*354+46,866),(16,19,25))
    d=ImageDraw.Draw(board)
    d.text((26,19),'D E E P A K     /     P O R T R A I T S',font=font(22),fill='#ecd4b8')
    d.text((board.width-26,19),'SOURCE   /   '+('4K FILM' if final else '4K LIGHTING TEST'),font=font(20),fill='#daa878',anchor='ra')
    for j,(key,n) in enumerate(zip(names,frames)):
        meta=info[key];x,y=meta['crop'][:2];w,h=meta['size']
        u,v=meta['uv']
        x+=w*u-meta['origin'][0];y+=h*v-meta['origin'][1]
        frac={'seat':.137,'shoulder':.097,'shade':.108,'tower':.103}.get(key,.096)
        rad=frac*h
        raw=Image.open('assets/raw/'+meta['source'])
        fx,fy=faces.get(str(n),{}).get(key,(.5,.23))
        plate=frame(n,final)
        scale=plate.width
        X,Y,top,height,power=cast[key]
        dist=np.linalg.norm(rail[n,1:4]-np.array([X,Y,top-v*height]))-height*.08
        rr=scale*frac*height/dist/load('assets/meshes/'+key+'.json')['height_factor']*1.025
        for i,(img,px,py,r) in enumerate([(raw,x,y,rad),(plate,plate.width*fx,plate.height*fy,rr)]):
            mx=np.clip(px,r,img.width-r);my=np.clip(py,r,img.height-r)
            part=img.crop((mx-r,my-r,mx+r,my+r)).resize((349,349),Image.Resampling.LANCZOS)
            board.paste(part,(26+354*j,70+355*i))
        d.text((27+j*354,792),names[key],font=font(21),fill='#e3e6ef')
        d.text((27+j*354,821),'%.2f s'%(n/60),font=font(18),fill='#abb4c4')
    board.save('analysis/portraits.jpg',quality=97,subsampling=0)
    board.resize((1262,433),Image.Resampling.LANCZOS).save('cache/portraits.jpg',quality=96)
    p=frame(1080,final)
    p.crop((round(p.width*.58),0,p.width,int(p.height*.81))).save('analysis/shoulder_detail.jpg',quality=98,subsampling=0)
def comparison():
    times=[480,720,900,1080,1155,1416,1650]
    im=Image.new('RGB',(1624,363*len(times)+65),(12,16,21));d=ImageDraw.Draw(im)
    for j,v in enumerate(['V2    /    Original pass','V3    /    Closed sculptures']):
        d.text((j*808+9,16),v,font=font(25),fill='#e6c7a9')
        for i,n in enumerate(times):
            p=Path('../title_card_v2' if j==0 else '.')/'output/preview'/('%05d.png'%n)
            if not p.exists():continue
            plate=Image.open(p).resize((800,340),Image.Resampling.LANCZOS)
            im.paste(plate,(j*808+8,55+i*363))
            d.text((j*808+9,397+i*363),f'{n/60:05.2f} s',font=font(15),fill='#aaaeb6')
    im.save('analysis/v2_v3.jpg',quality=96)
if __name__=='__main__':
    faces('--test' not in sys.argv)
    if Path('../title_card_v2/output/preview').exists():comparison()
