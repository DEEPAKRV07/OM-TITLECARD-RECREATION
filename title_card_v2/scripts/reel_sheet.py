"""A clean six-frame reading copy, sampled directly from the finished movie."""
from common import *
import cv2
from PIL import Image
def proof():
    cap=cv2.VideoCapture('output/final/title_card_universal_1080p.mp4')
    assert cap.isOpened()
    canvas=Image.new('RGB',(1608,1036),(5,6,9))
    for i,t in enumerate([8.57,12.43,15.14,19.25,23.8,27.94]):
        cap.set(cv2.CAP_PROP_POS_FRAMES,min(int(cap.get(cv2.CAP_PROP_FRAME_COUNT))-1,round(t*cap.get(cv2.CAP_PROP_FPS))));ok,frame=cap.read();assert ok
        pic=Image.fromarray(frame[:,:,::-1]);pic=pic.resize((800,340),Image.Resampling.LANCZOS)
        canvas.paste(pic,((i%2)*808,(i//2)*348))
    cap.release()
    canvas.save('analysis/review.jpg',quality=96,subsampling=0)
    canvas.resize((1005,648),Image.Resampling.LANCZOS).save('cache/review.jpg',quality=94)
if __name__=='__main__':proof()
