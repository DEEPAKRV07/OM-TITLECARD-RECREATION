from common import *
import numpy as np,cv2
from scipy.signal import correlate
from PIL import Image,ImageDraw,ImageFont
prev=Path('output/preview')
def pairs():
    times=sorted([int(p.stem)/60 for p in prev.glob('0*.png')])
    Path('analysis/ref_frames').mkdir(exist_ok=True,parents=True)
    sh=Image.new('RGB',(1152,len(times)*268),(13,14,19));d=ImageDraw.Draw(sh);ft=ImageFont.load_default(size=16)
    cap=cv2.VideoCapture(str(source())) if list(P.parent.glob('InShot*.mp4')) else None
    for i,t in enumerate(times):
        n=round(t*60);y=i*268;f=prev/('%05d.png'%n)
        if not f.exists():continue
        a=Path('analysis/ref_frames/%05d.jpg'%n)
        if not a.exists() and cap:
            cap.set(cv2.CAP_PROP_POS_FRAMES,n);ok,im=cap.read()
            if ok:cv2.imwrite(str(a),cv2.resize(im,(720,302)))
        if a.exists():sh.paste(Image.open(a).resize((572,240)),(0,y+25))
        sh.paste(Image.open(f).resize((572,243),Image.Resampling.LANCZOS),(580,y+25))
        d.text((6,y+2),f'{t:05.2f} s    Reference',font=ft);d.text((587,y+2),'DEEPAK    /    Render',font=ft,fill='#FFBC91')
    sh.save(prev/'side_by_side_qa.png')
def mono(src,offset=0):
    return np.frombuffer(sp.check_output(['ffmpeg','-loglevel','error','-ss',str(offset),'-i',str(src),'-vn','-ac','1','-t','28','-ar','12000','-f','f32le','-']),np.float32)
def check(path,all_frames=True):
    c=load();fps=c['project']['fps'];a=c['audio']
    info=probe(path);v,u=info['streams'][:2]
    report={'video':{k:v.get(k) for k in ('codec_name','width','height','pix_fmt','profile','level','color_space','color_transfer','color_primaries','avg_frame_rate','duration','nb_frames','bit_rate')},'audio':{k:u.get(k) for k in ('codec_name','channels','start_time','bit_rate','duration')}}
    with open(path,'rb') as f:
        head=f.read(500000)
        report['faststart']=0<head.find(b'moov')<head.find(b'mdat')
    m=mono(path);q=mono('assets/audio/score.wav' if a['path']=='auto' else a['path'],a['start_offset'])
    cross=correlate(m,q,'full',method='fft');delta=float((cross.argmax()-len(q)+1)/12000)
    report['audio_lag_s']=delta;report['score_correlation']=float(cross.max()/np.linalg.norm(m)/np.linalg.norm(q))
    assert v['codec_name']=='h264' and v['pix_fmt']=='yuv420p' and v['color_space']=='bt709' and u['codec_name']=='aac' and v['avg_frame_rate']==str(fps)+'/1'
    assert report['faststart'] and abs(delta)<.02 and int(v['nb_frames'])==round(fps*a['beats']['end'])
    if all_frames:
        frames=np.frombuffer(sp.check_output(['ffmpeg','-loglevel','error','-i',str(path),'-an','-vf','scale=320:136:flags=area','-pix_fmt','gray','-f','rawvideo','-']),np.uint8).reshape(-1,136,320)
        diff=np.abs(np.diff(frames.astype('int16'),axis=0)).mean((1,2))
        times=np.arange(len(frames))/fps
        active=(times>7.3)&(times<a['beats']['fade'])
        report['near_black_active']=np.where(active&(frames.mean((1,2))<5))[0].tolist()
        report['static_active_pairs']=np.where(active[:-1]&(diff<.02))[0].tolist()
        report['largest_changes']=[[int(i)+1,round(float(diff[i]),2)] for i in np.argsort(-diff)[:16]]
        report['final_black']=float(frames[-1].mean())
        report['frames_decoded']=len(frames)
        report['lit_face_sample_Y_percent']={}

        if Path('analysis/face_samples.json').exists():
            for n,spots in load('analysis/face_samples.json').items():
                values={}
                for person,(x,y) in spots.items():
                    i=int(x*320);j=int(y*136)
                    patch=frames[int(n),j-2:j+3,i-2:i+3]
                    values[person]=round(float(patch.mean()/2.55),1)
                report['lit_face_sample_Y_percent'][str(round(int(n)/fps,2))]=values
        report['clipped_pixels_pct']=round(float(np.mean(frames[active]>251)*100),4)
        diagnostics={}
        for slot in load('assets/manifest.json'):
            im=cv2.imread('assets/cutouts/'+slot+'.png',-1)
            alpha=im[:,:,3];rim=(alpha>15)&(alpha<240)
            diagnostics[slot]={'edge_mean':round(float(im[:,:,1][rim].mean()),1),'solid_border_pixels':int(sum(np.sum(v>192)for v in (alpha[0],alpha[-1],alpha[:,0],alpha[:,-1])))}
        report['matte_checks']=diagnostics
        assert not report['near_black_active'] and len(frames)==round(fps*a['beats']['end'])
        assert report['final_black']<1.5
    key='master_4k' if '4k' in str(path) else ('preview' if '720p' in str(path) else 'universal_1080p')
    assert [int(v['width']),int(v['height'])]==c['project']['resolutions'][key]
    save('logs/'+Path(path).stem+'_qa.json',report)
    print({k:v for k,v in report.items() if k not in ['matte_checks','lit_face_sample_Y_percent']})
def grid():
    files=sorted(Path('output/preview').glob('0*.png'))
    sheet=Image.new('RGB',(1440,218*((len(files)+2)//3)),(16,16,19))
    dr=ImageDraw.Draw(sheet)
    for j,f in enumerate(files):
        x=j%3*480;y=j//3*218
        sheet.paste(Image.open(f).resize((478,203),Image.Resampling.LANCZOS),(x,y))
        dr.text((x+8,y+203),str(round(float(f.stem)/60,3)),font=ImageFont.load_default(size=13))
    sheet.save('analysis/flight.jpg',quality=94)

def edge():
    samples=[(480,.707,.77),(480,.25,.693),(720,.34,.76),(720,.796,.81),(990,.258,.787),(1155,.51,.825),(1155,.292,.796),(1155,.77,.78),(1260,.893,.69),(1650,.5,.24)]
    sheet=Image.new('RGB',(1200,5*312),(20,23,27));dr=ImageDraw.Draw(sheet)
    for j,(n,u,v) in enumerate(samples):
        im=Image.open(prev/('%05d.png'%n));x=min(im.width-596,max(0,int(u*im.width)-298));y=min(im.height-282,max(0,int(v*im.height)-141))
        xx=j%2*600;yy=j//2*312;sheet.paste(im.crop((x,y,x+596,y+282)),(xx,yy+22))
        dr.text((xx+8,yy+1),'%.2f s'% (n/60),font=ImageFont.load_default(size=14))
    sheet.save('analysis/feet.jpg',quality=97)
if __name__=='__main__':
    if len(sys.argv)==1:grid();edge();pairs()
    for filename in sys.argv[1:]:check(filename)
