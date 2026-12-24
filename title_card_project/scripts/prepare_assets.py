from scan import *

roles=['right-facing sunglasses','seated on steps','adjusting sunglasses','hand behind neck','frontal shirt','printed shirt stance','silver frontal','left profile','hands in pockets','close-up','leather jacket left','diagonal glasses macro','standing on ridge','suit in motion','full body profile hero']
# Art direction on a normalized contact sheet, separate from the identity matte
faces=[(228,106),(220,49),(237,93),(218,63),(230,58),(218,57),(229,70),(209,71),(216,58),(228,91),(212,60),(239,104),(235,56),(201,72),(226,40)]
def prep():
    files=scan(); cfg=load(); opt=cfg['assets']
    try:mattes(files)
    except Exception as e:Path('logs/matte_fallback.txt').write_text(str(e))

    known=load('assets/slots.json') if Path('assets/slots.json').exists() else {f:f'{i:02d}' for i,f in enumerate(files,1)}
    qa=Image.new('RGB',(1440,310*((len(files)+max(map(int,known.values()),default=0)-len(known)+4)//5)),(66,76,93)); draw=ImageDraw.Draw(qa)
    prior=[]; hero=None
    # Prefer a landscape original when exact duplicates have a portrait counterpart.
    files=dict(sorted(files.items(),key=lambda kv:abs(kv[1]['size'][0]/kv[1]['size'][1]-16/9)))
    for f,item in files.items():
        if f not in known: known[f]='%02d'%(max(map(int,known.values()),default=0)+1)
        slot=known[f]; i=int(slot); item.update(slot=slot,role=roles[i-1] if i<=15 else 'extra')
        if '10551369565358252182' in f or '805a072c' in f:hero=slot
        dup=None
        for fn,v in prior:
            dist=(int(v['dhash'],16)^int(item['dhash'],16)).bit_count()
            if v['hash']==item['hash'] or dist<=3:
                dup=fn;break
        if dup:
            item.update(status='skipped',reason='duplicate or near match: '+dup);continue
        prior.append((f,item))
        im=cv2.imread(str(raw/f));h,w=im.shape[:2]; ar=w/h
        path=Path('cache',item['hash'][:16]+'.png')
        if path.exists():m=cv2.resize(cv2.imread(str(path),0),(w,h),interpolation=cv2.INTER_CUBIC)
        else:
            m=np.zeros((h,w),np.uint8)
            cv2.grabCut(im,m,(w//8,5,w*3//4,h-6),None,None,5,cv2.GC_INIT_WITH_RECT)
            m=(m%2)*255
        m[int(.76*h):,int(.862*w):]=0
        if i==2 and (w,h)==(2688,1512):
            steps=np.array([(172,752),(217,643),(348,604),(349,558),(362,546),(379,535),(466,517),(465,481),(478,458),(547,446),(602,471),(649,411),(800,371),(1091,376),(1163,404),(1126,457),(1187,481),(1207,595),(1102,742),(1011,756)])*2
            cv2.fillPoly(m,[steps],255)
        if i==15 and (w,h)==(2688,1512):
            pts=[(1206,1338),(1206,1436),(1218,1446),(1320,1477),(1394,1464),(1390,1430),(1360,1394),(1324,1378),(1306,1321)]
            cv2.fillPoly(m,[np.array(pts)],255)
        if i==5 and (w,h)==(2688,1512):m[990:,:1056]=0
        if i==12 and (w,h)==(2688,1512):cv2.fillPoly(m,[np.array([(0,966),(602,966),(471,1440),(0,1512)])],0)
        if i==13 and (w,h)==(2688,1512):m[1439:,:]=0
        thresh={5:110,7:140,12:118,13:140,15:58}.get(i,85)
        mn=(m>=thresh).astype('uint8')
        n,l,stats,_=cv2.connectedComponentsWithStats(mn)
        mask=(l==1+np.argmax(stats[1:,4])).astype('uint8')*255
        # Only fill pinholes. Preserve arm and leg openings.
        ct,_=cv2.findContours(255-mask,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_SIMPLE)
        for c in ct:
            if cv2.contourArea(c)<2500: cv2.drawContours(mask,[c],0,255,-1)
        if i==5 and (w,h)==(2688,1512):cv2.fillPoly(mask,[np.array([[1090,1110],[1540,1110],[1560,1509],[1120,1509]])],255)
        if i==15 and (w,h)==(2688,1512):cv2.fillPoly(mask,[np.array([[1260,220],[1290,230],[1300,386],[1260,408]])],255)
        y8=cv2.cvtColor(im,cv2.COLOR_BGR2GRAY)
        smooth=cv2.bilateralFilter(y8,7,19,3)
        v=cv2.addWeighted(smooth,opt['face_smooth_strength'],y8,1-opt['face_smooth_strength'],0)
        detail=cv2.createCLAHE(clipLimit=1.35,tileGridSize=(16,12)).apply(v)
        tone=v.astype('f')/255
        amt=opt['dull_lift_strength']
        tone=(tone**(1-.27*amt))+.18*amt*(detail.astype('f')-v)/255
        tone+=.34*(tone-cv2.GaussianBlur(tone,(0,0),1.5))
        out=np.repeat(np.clip(tone[:,:,None]*250,0,255),3,axis=2)
        if opt['preserve_color_accents']:out+=im.astype('f')-y8[:,:,None]
        x,y,b,d=cv2.boundingRect(mask)
        x0=max(0,x-10);y0=max(0,y-10);x1=min(w,x+b+10);y1=min(h,y+d+10)
        alpha=cv2.GaussianBlur(mask,(7,7),1.2).astype('f')
        if i==2:
            xx=np.arange(w)/w; alpha*=np.clip(np.minimum(xx-.144,.87-xx)*15,0,1)
        if y1>=h-5 and i!=12 or i==13:
            fade=.982 if i==2 else .85
            alpha*=np.clip((1-np.arange(h)/h)/(1-fade),0,1)[:,None]**.72
        rgba=np.uint8(np.clip(np.dstack([out,alpha]),0,255))[y0:y1,x0:x1]
        rgba[rgba[:,:,3]==0,:3]=0
        cv2.imwrite('assets/cutouts/'+slot+'.png',rgba)
        fx,fy=faces[i-1] if i<=len(faces) else (227,51)
        face=[(w*fx/454-x0)/(x1-x0),(h*fy/254-y0)/(y1-y0)]
        item.update(status='kept',reason='unique pose' if ar>1 else 'distinct left profile without a landscape twin',crop=[x0,y0,x1,y1],face_uv=face,corner_max=int(alpha[int(.8*h):,int(.89*w):].max()))
        small=ImageOps.contain(Image.fromarray(cv2.cvtColor(rgba,cv2.COLOR_BGRA2RGBA)),(282,278))
        pos=((i-1)%5*288,(i-1)//5*310);qa.paste(small,(pos[0]+144-small.width//2,pos[1]+278-small.height),small);draw.text((pos[0]+5,pos[1]+283),slot+'   '+item['role'],font=ImageFont.load_default(size=15))
    save('assets/slots.json',known);save('assets/assets_manifest.json',files)
    if hero and opt['finale_hero']=='15':opt['finale_hero']=hero;save('config.json',cfg)
    qa.save('assets/qa/cutout_sheet.png')
if __name__=='__main__':prep()

