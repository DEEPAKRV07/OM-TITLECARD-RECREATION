"""Extract any pale-region warnings and their neighboring frames for a visual check."""
from common import *
import cv2
import numpy as np
from PIL import Image,ImageDraw
def review(slug,path):
    flags=load('logs/'+slug+'_blocks.json')['events']
    if not flags:return
    sheet=Image.new('RGB',(1020,min(15,len(flags))*228),(12,17,22))
    d=ImageDraw.Draw(sheet)
    cap=cv2.VideoCapture(path)
    for i,(frame,x,y,w,h) in enumerate(flags[:15]):
        cap.set(1,frame-1)
        for j in range(3):
            ok,im=cap.read()
            assert ok
            height,width=im.shape[:2]
            u=int((x+.5*w)*width/640);v=int((y+.5*h)*height/272)
            tile=cv2.getRectSubPix(im,(int(width*.178),int(width*.107)),(u,v))
            tile=cv2.resize(tile,(338,201),interpolation=cv2.INTER_AREA)
            sheet.paste(Image.fromarray(tile[:,:,::-1]),(j*340,i*228))
            d.text((j*340+7,i*228+205),'%s   %04d'%(slug,frame+j-1))
    cap.release()
    sheet.save('analysis/'+slug+'_highlights.jpg',quality=97)
if __name__=='__main__':
    for slug,p in [('preview','preview/preview_720p'),('universal','final/title_card_universal_1080p'),('master','final/title_card_4k_master')]:
        if Path('logs/'+slug+'_blocks.json').exists():review(slug,'output/'+p+'.mp4')
