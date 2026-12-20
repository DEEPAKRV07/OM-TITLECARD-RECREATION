"""Render inspection plates from the scene's seven closed meshes."""
from studio import *
order=['shade','hand','calm','shoulder','suit','seat','tower']
def font(n):
    arial=Path(os.environ.get('WINDIR','.'))/'Fonts/arial.ttf'
    return ImageFont.truetype(str(arial),n) if arial.exists() else ImageFont.load_default(size=n)
def sheet():
    tags=order
    c=load()['sculpture']
    w=2464
    page=Image.new("RGB",(w,896),(30,34,42));d=ImageDraw.Draw(page)
    d.text((32,22),'D E E P A K     /     V 3',font=font(24),fill='#ede2cf')
    d.text((w-32,24),'CAST     •     SILVER    /    07',anchor='ra',font=font(20),fill='#a0acbc')
    d.line((32,70,w-32,70),fill=(68,76,85),width=1)
    d.line((32,821,w-32,821),fill=(68,76,85),width=1)
    studio=Studio((848,1480))
    left=18
    names=['Adjusting sunglasses','Hand behind neck','Relaxed stance','Over the shoulder','Blazer in profile','Seated blazer','Hero on the ridge']
    for i,tag in enumerate(tags):
        studio.bind(tag)
        size=740 if tag!='seat' else 504
        angle=0 if tag=='shoulder' else 5 if tag=='suit' else 0
        im=studio.pic(angle,True)
        wide=[290,386,294,366,308,400,380][i]
        img=im.resize((round(424*size/740),size),Image.Resampling.LANCZOS)
        img=img.crop(((img.width-wide)//2,0,(img.width-wide)//2+wide,size)) if img.width>=wide else img
        page.paste(img,(left+(wide-img.width)//2,818-size))
        d.text((left+wide//2,841),f'{i+1:02}    '+names[i],font=font(21),fill='#dce0e7',anchor='ma')
        left+=wide
    page.save('analysis/cast.jpg',quality=96,subsampling=0)
    page.resize((1232,448),Image.Resampling.LANCZOS).save('cache/cast.jpg',quality=95)
    studio.bind('shoulder')
    out=Image.new('RGB',(3*424,798),(20,23,28))
    d=ImageDraw.Draw(out)
    for i,(a,clay) in enumerate([(0,False),(0,True),(-11,False)]):
        out.paste(studio.pic(a,not clay).resize((424,740),Image.Resampling.LANCZOS),(424*i,0))
        d.text((424*i+212,761),['Portrait view','Clay • portrait view','Left stance'][i],anchor='ma',font=font(20),fill='white')
    out.save('analysis/shoulder_stance.jpg',quality=96)
if __name__=='__main__':sheet()
