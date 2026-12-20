from common import *
import numpy as np,cv2
from scipy.signal import correlate
from PIL import Image,ImageDraw,ImageFont
prev=Path('output/preview')
def pairs():
    times=[0,2,6.9,7.63,8,9,10.6,12,14,15,16.7,18.45,19,19.8,21,22.5,22.75,23.5,24.6,26,26.45,27.5,28.92]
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
        for t,x,y in [(8,.546,.26),(9,.42,.208),(10.6,.327,.326),(12,.238,.262),(14,.498,.26),(15,.687,.381),(16.7,.421,.30),(18.45,.463,.76),(19,.54,.52),(21,.493,.221),(23.5,.535,.259),(26,.535,.236),(27.5,.535,.227)]:
            n=round(t*fps);i=int(x*320);j=int(y*136)
            roi=frames[n,j-2:j+3,i-2:i+3]
            report['lit_face_sample_Y_percent'][str(t)]=round(float(roi.mean()/2.55),1)
        report['clipped_pixels_pct']=round(float(np.mean(frames[active]>251)*100),4)
        report['clear_corner_masks']=all(v['corner_max']==0 for v in load('assets/assets_manifest.json').values() if v['status']=='kept')
        diagnostics={}
        for slot in Path('assets/cutouts').glob('*.png'):
            im=cv2.imread(str(slot),-1);alpha=im[:,:,3];rim=(alpha>15)&(alpha<240)
            diagnostics[slot.stem]={'edge_mean':round(float(im[:,:,1][rim].mean()),1),'transparent_nonzero_rgb':int(np.count_nonzero(im[:,:,1][alpha==0]))}
        report['matte_checks']=diagnostics
    save('logs/'+Path(path).stem+'_qa.json',report)
    print({k:v for k,v in report.items() if k!='matte_checks'})
if __name__=='__main__':
    if len(sys.argv)==1:pairs()
    else:check(sys.argv[1])

