from common import *
import cv2, numpy as np
from scipy import signal
def audio(path):
    samples=np.frombuffer(sp.check_output(['ffmpeg','-loglevel','error','-i',path,'-ac','1','-ar','24000','-f','f32le','-']),np.float32)
    f,t,z=signal.stft(samples,24000,nperseg=1440,noverlap=1320)
    a=np.abs(z); flux=np.maximum(0,np.diff(np.log(1+100*a),axis=1)).sum(0)
    bass=np.sqrt((a[f<145]**2).sum(0));peaks=signal.find_peaks(flux,distance=32,prominence=flux.max()*.095)[0]
    return dict(peak=float(np.max(abs(samples))),onsets=[[round(t[i+1],3),round(float(flux[i]/flux.max()),2)] for i in peaks], bass=[round(t[i],3) for i in signal.find_peaks(bass,distance=55,prominence=bass.max()*.23)[0]])
def analyze():
    src=source(); data=probe(src)
    sp.run(['ffmpeg','-loglevel','error','-y','-i',src,'-vn','-c:a','pcm_s24le','assets/audio/score.wav'],check=True)
    data['audio']=audio(src)
    cap=cv2.VideoCapture(str(src)); arr=[]; frames=[];last=0
    while True:
        ok,im=cap.read()
        if not ok:break
        t=cap.get(cv2.CAP_PROP_POS_MSEC)/1000
        sm=cv2.resize(im,(480,202),interpolation=cv2.INTER_AREA)
        frames.append(sm)
        b,g,r=sm.mean((0,1)); y,x=np.where(sm[:,:,2]>55)
        arr.append([t,b,g,r,x.mean()/480 if len(x) else -1,cv2.absdiff(sm,frames[-2]).mean() if len(frames)>1 else 0,sm.max()])
    a=np.array(arr)
    np.savetxt('analysis/measurements.csv',a,delimiter=',',header='time,B,G,R,bright_center,change,peak',fmt='%.5f')
    peaks=signal.find_peaks(a[:,5],distance=9,height=6)[0]
    print('cuts',[(round(a[i,0],3),round(a[i,5],1)) for i in peaks])
    print('letters',[(round(t,3),round(x,3),int(m)) for t,_,_,_,x,_,m in a[:410:5]])
    print('audio',data['audio'])
    cuts=[0,1.6,3.2,4.75,5.8,6.25,6.55,7.4,9.3,12.25,14,16,18.8,19.65,22,22.4,23,26.4,28.5]+a[peaks,0].tolist()
    for i,sm in enumerate(frames):
        t=a[i,0]
        if i%30==0 or min(abs(t-v) for v in cuts)<.32:
            cv2.imwrite('analysis/ref_frames/%05d.jpg'%i,sm)
    data['change_peaks_s']=a[peaks,0].round(4).tolist()
    save('analysis/scene_breakdown.json',data)
    idx=[int(x*60) for x in np.arange(6.25,29.75,.25)]
    for i in idx:cv2.putText(frames[i],str(round(a[i,0],3)),(5,24),0,.7,(30,240,250),2)
    cv2.imwrite('analysis/cuts.jpg',np.vstack([np.hstack([cv2.resize(frames[i],(280,118)) for i in row]) for row in np.array(idx[:90]).reshape(-1,5)]))
if __name__=='__main__': analyze()

