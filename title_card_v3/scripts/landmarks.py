"""Fit facial landmarks on the approved, full-resolution source views only. Optional to regenerate."""
from common import *
import cv2,numpy as np
import mediapipe as mp
from mediapipe.tasks import python
from mediapipe.tasks.python import vision
from anatomy import poses
def fit():
    path=Path('cache/face_landmarker.task')
    if not path.exists():
        from urllib.request import urlretrieve
        urlretrieve('https://storage.googleapis.com/mediapipe-models/face_landmarker/face_landmarker/float16/1/face_landmarker.task',path)
    opt=vision.FaceLandmarkerOptions(base_options=python.BaseOptions(model_asset_path=str(path)),num_faces=1,min_face_detection_confidence=.22,min_face_presence_confidence=.3)
    tool=vision.FaceLandmarker.create_from_options(opt)
    out={};grid=np.full((326,7*200,3),45,np.uint8)
    for n,(tag,meta) in enumerate(load('assets/atelier/registration.json').items()):
        im=cv2.imread('assets/raw/'+meta['source'])
        xx,yy,_,_=meta['crop'];w,h=meta['size'];offset=meta['origin'][0]
        ax,ay,hgt=poses[tag].origin
        size=int(h/hgt*163);cx,cy=poses[tag].face[:2]
        cx=int((cx-ax)*h/hgt-offset+xx);cy=int((cy-ay)*h/hgt+yy)
        start=cx-size//2;top=cy-int(size*.55)
        tile=cv2.getRectSubPix(im,(size,size),(start+size*.5,top+size*.5))
        crop=cv2.resize(tile,(460,460))
        for k in range(3):
            img=crop if k==0 else cv2.convertScaleAbs(crop,alpha=1.8,beta=13)
            if k==2:img=cv2.flip(img,1)
            r=tool.detect(mp.Image(image_format=mp.ImageFormat.SRGB,data=cv2.cvtColor(img,cv2.COLOR_BGR2RGB)))
            if r.face_landmarks:break
        grid[0:200,n*200:n*200+200]=cv2.resize(crop,(200,200))
        if tag=='tower':
            cv2.putText(grid,'Manual profile',(n*200+14,264),cv2.FONT_HERSHEY_SIMPLEX,.63,(220,230,255),1,cv2.LINE_AA)
            continue
        if not r.face_landmarks:print('manual',tag);continue
        lm=np.array([[(1-l.x if k==2 else l.x),l.y,-l.z]for l in r.face_landmarks[0]][:468])
        pts=(lm*size+[start-xx+offset,top-yy,0])*(hgt/h)+[ax,ay,0]
        out[tag]=np.round(pts,4).tolist()
        print(tag,len(pts),pts[[1,33,263,152,10]].round(1).tolist())
        for v in lm:cv2.circle(crop,(int(v[0]*460),int(v[1]*460)),2,(110,200,255),-1)
        grid[200:326,n*200:n*200+200]=cv2.resize(crop,(200,200))[41:167]
    save('assets/atelier/landmarks.json',out)
    cv2.imwrite('analysis/landmarks.jpg',grid)
if __name__=='__main__':fit()

