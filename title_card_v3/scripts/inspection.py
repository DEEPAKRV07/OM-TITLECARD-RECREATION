"""Contact samples from the encoded file at frames between the scene proofs."""
from common import *
import cv2,numpy as np
from PIL import Image,ImageDraw,ImageFont
def collect(filename,slug):
    times=[6.65,7.34,8.53,9.55,10.16,10.71,11.48,12.35,13.15,13.76,14.63,15.56,16.16,16.92,17.42,17.83,18.4,18.85,19.58,20.08,20.70,21.09,21.34,21.63,21.9,22.23,22.51,22.74,23.06,24.04,25.19,25.85,26.41,26.44,27.74,28.44]
    cap=cv2.VideoCapture(str(filename));assert cap.isOpened()
    fps=cap.get(cv2.CAP_PROP_FPS)
    canvas=Image.new('RGB',(4*488,9*226),(11,16,24));dr=ImageDraw.Draw(canvas)
    t=0
    for j,num in enumerate(times):
        if round(num*fps)>=cap.get(cv2.CAP_PROP_FRAME_COUNT):break
        target=round(num*fps)
        while t<target:
            assert cap.grab()
            t+=1
        ok,frame=cap.read();assert ok;t+=1
        im=Image.fromarray(cv2.resize(frame,(486,206),interpolation=cv2.INTER_AREA)[:,:,::-1])
        x=j%4*488;y=j//4*226
        canvas.paste(im,(x,y));dr.text((x+6,y+206),'%.3f s  /  %04d'% (target/fps,target),font=ImageFont.load_default(size=13))
    canvas.save('analysis/'+slug+'_motion.jpg',quality=96)
    canvas.resize((1240,1292),Image.Resampling.LANCZOS).save('cache/'+slug+'_lite.jpg',quality=94)
    cap.release()
if __name__=='__main__':collect(sys.argv[1],sys.argv[2])
