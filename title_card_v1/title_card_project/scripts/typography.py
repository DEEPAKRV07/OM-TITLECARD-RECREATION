from common import *
from PIL import ImageFont, Image, ImageDraw,ImageOps,features
import numpy as np, cv2,uharfbuzz as hb
F=Path('assets/fonts')
def raster(s,font,w,h,space=0,thick=0):
    font=str(font)
    face=hb.Face(Path(font).read_bytes()); buf=hb.Buffer();buf.add_str(s);buf.guess_segment_properties()
    hb.shape(hb.Font(face),buf)
    assert all(g.codepoint for g in buf.glyph_infos),f'Unsupported glyph for {s!r} in {font}'
    assert features.check('raqm'),'Pillow with RAQM is required for Tamil'
    ft=ImageFont.truetype(font,1000,layout_engine=ImageFont.Layout.RAQM)
    try:ft.set_variation_by_axes([min(870,x['maximum']) if x['maximum']>500 else x['maximum'] for x in ft.get_variation_axes()])
    except OSError:pass
    chars=list(s) if space else [s]
    parts=[]
    for c in chars:
        pic=Image.new('L',(int(ft.getlength(c))+450,2200));d=ImageDraw.Draw(pic)
        d.text((200,1300),c,font=ft,anchor='ls',fill=255,stroke_width=thick,stroke_fill=255)
        if not pic.getbbox():pic=Image.new('L',(250,2200))
        else:
            a,_,b,_=pic.getbbox();pic=pic.crop((a,0,b,pic.height))
        parts.append(pic)
    res=Image.new('L',(sum(p.width for p in parts)+(len(parts)-1)*space,2200));x=0
    for part in parts:res.paste(part,(x,0));x+=part.width+space
    res=res.crop(res.getbbox()).resize((w,h),Image.Resampling.LANCZOS)
    return np.array(ImageOps.expand(res,border=8))
def plate(name,m,cfg):
    h,w=m.shape
    rng=np.random.default_rng(432)
    y,x=np.ogrid[:h,:w]; x=x.astype('f')/w;y=y.astype('f')/h
    def tex(a,b):return cv2.resize(rng.standard_normal((a,b),dtype='f'),(w,h),interpolation=cv2.INTER_CUBIC)
    surf=tex(8,22)*.04+tex(22,66)*.035+tex(h,28)*.028+tex(h//3,w//3)*.036+tex(h,w)*.052
    cuts=np.zeros_like(m)
    for j in range(2700):
        a,b=rng.integers(w),rng.integers(h)
        cv2.line(cuts,(a,b),(a+int(rng.normal()*25),b+int(rng.normal()*18)),int(rng.uniform(36,200)),int(rng.choice([1,1,1,2,3])),cv2.LINE_AA)
    surf-=cuts*.0013
    dist=cv2.distanceTransform((m>128).astype('uint8'),cv2.DIST_L2,5)
    d=dist/max(4,h*cfg['bevel_depth'])
    s=np.clip(d+surf*.42,0,1)
    n=cv2.GaussianBlur(s,(0,0),1.45)
    normal=np.gradient(n)
    slant=-(normal[0]*1.5+normal[1])*h*.032
    brush=.29+.48*(1-y)**2+.105*np.sin(11*y+.6+x*3)+.105*np.cos(11*x-1.1)+.19*np.exp(-((y+x*.22-.68)/.13)**2)
    bevel=np.clip(.52+slant*.6+.28*np.sin(24*x+y*13),.04,1.06)
    value=np.where(d<.96,bevel,brush)
    value+=.39*np.exp(-((d-1.08)*10)**2)-.32*np.exp(-((d-1.35)*6)**2)+.35*np.exp(-((d-.12)*10)**2)
    value+=surf*(.9+.8*cfg['roughness'])+.14
    if 'sub' in name:value=.56+.52*value
    rgb=np.dstack([value*1.04,value*1.005,value*.962])
    rgba=np.dstack([np.uint8(np.clip(rgb*243,4,255)),m])
    Image.fromarray(rgba).save('assets/fx/'+name+'.png')
    contours,_=cv2.findContours((m>127).astype('uint8'),cv2.RETR_LIST,cv2.CHAIN_APPROX_SIMPLE)
    save('assets/fx/'+name+'.json',[[[round(float(a/w-.5),6),round(float(.5-b/h),6)]for a,b in cv2.approxPolyDP(p,1.25,True)[:,0]]for p in contours if cv2.contourArea(p)>30])
    return Image.fromarray(rgba)
def build():
    c=load(); p=c['project'];t=c['typography']
    primary,ta,sub=[F/b if t[a]=='auto' else Path(t[a]) for a,b in [('primary_font','Graduate-Regular.ttf'),('secondary_font','Tamil.ttf'),('subtitle_font','Graduate-Regular.ttf')]]
    for name,title,subtitle,w in [('en',p['title_primary'],p['subtitle_top'],2830),('ta',p['title_secondary'],p['subtitle_top'] if p['keep_english_subtitle_on_tamil_swap'] else p['subtitle_secondary'],2020)]:
        eng=name=='en'
        main=plate(name,raster(title,primary if eng else ta,4608,880 if eng else 1410,55 if eng else 0,40 if eng else 12),t)
        iseng=subtitle==p['subtitle_top']
        small=plate(name+'sub',raster(subtitle,sub if iseng else ta,4112,485 if iseng else 1028,340 if iseng else 0,47 if iseng else 11),t)
        card=Image.new('RGBA',(3840,1632));sw=993 if iseng else 780;sh=119 if iseng else 194;mh=540 if eng else 615
        card.alpha_composite(main.resize((w,mh),Image.Resampling.LANCZOS),((3840-w)//2,640))
        card.alpha_composite(small.resize((sw,sh),Image.Resampling.LANCZOS),((3840-sw)//2,568-sh))
        card.save('output/final/stills/'+name+'_title.png')
        bg=Image.new('RGB',card.size,(32,8,9));bg.paste(card,mask=card);bg.resize((1152,490),Image.Resampling.LANCZOS).save('assets/qa/'+name+'.png')
    for i,ch in enumerate(p['subtitle_top']):
        wid=[560,464,455,465,560,471][i] if i<6 else 460
        if ch=='A':
            img=Image.new('L',(560,440));ImageDraw.Draw(img).polygon([(0,439),(278,0),(287,0),(559,439),(470,439),(281,135),(90,439)],fill=255)
        else:img=Image.fromarray(raster(ch,Path(os.environ.get('WINDIR',''))/'Fonts/arial.ttf' if (Path(os.environ.get('WINDIR',''))/'Fonts/arial.ttf').exists() else primary,wid,440,0,5)[8:-8,8:-8])
        img=ImageOps.expand(img,4);rgba=Image.new('RGBA',img.size,t['intro_color']);rgba.putalpha(img);rgba.save('assets/fx/letter%d.png'%i)
if __name__=='__main__':build()

