"""Detect a saturated 0.83 tile from a bad bloom source after encoding."""
from common import *
import numpy as np, cv2
def scan(path,save_as):
    proc=sp.Popen(['ffmpeg','-v','error','-i',str(path),'-vf','scale=640:272:flags=area','-f','rawvideo','-pix_fmt','gray','-'],stdout=sp.PIPE)
    i=0;bad=[]
    while True:
        data=proc.stdout.read(640*272)
        if not data:break
        y=np.frombuffer(data,np.uint8).reshape((272,640))
        r=cv2.inRange(y,204,217)
        core=cv2.erode(r,np.ones((10,10),'uint8'))
        if np.count_nonzero(core)>4:
            x,y,w,h=cv2.boundingRect(core)
            bad.append([i,x,y,w,h])
        i+=1
    assert proc.wait()==0
    print(save_as,i,len(bad),bad[:8])
    save('logs/'+save_as+'_blocks.json',dict(decoded=i,events=bad))
    return bad
if __name__=='__main__':scan(Path(sys.argv[1]),sys.argv[2])
