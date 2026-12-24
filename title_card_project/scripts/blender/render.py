"""Headless OpenGL render pass running on Blender's evaluated scene."""
from pathlib import Path
import bpy,sys,os,json,math,time,subprocess as sp
import numpy as np
S=Path(__file__).resolve().parent;os.chdir(S.parents[1]);sys.path.insert(0,str(Path('cache/gpu').resolve()));sys.path.insert(0,str(S.parent));sys.path.insert(0,str(S))
import moderngl as gl
from PIL import Image
from post_compose import pipe
from materials_fx import rgb
sc=bpy.context.scene
cfg=json.loads(Path('config.json').read_text(encoding='utf-8-sig'))
p=cfg['project'];l=cfg['lighting'];f=cfg['fx'];b=cfg['audio']['beats'];ca=cfg['camera'];ty=cfg['typography'];fps=p['fps']
stages=json.loads(sc['stages'])
def smooth(a,b,x):
    k=max(0,min(1,(x-a)/(b-a)));return k*k*(3-2*k)
def pulse(t,peak):
    d=t-peak
    if d<0:return smooth(-.085,0,d)
    return math.exp(-5.8*d)+.19*math.exp(-((d-.17)/.07)**2)
def source(name):return (S/name).read_text(encoding='utf-8-sig')
def uniforms(shader,**kw):
    for k,v in kw.items():
        if k in shader:shader[k].value=v
def new(v,g):return ctx.program(vertex_shader=source(v+'.vert'),fragment_shader=source(g+'.frag'))
def full(shader):return ctx.vertex_array(shader,[])
def tex(file):
    if file not in textures:
        im=Image.open(file)
        if im.mode=='RGBA' and 'cutouts' in file:im=im.convert('RGBa')
        tx=ctx.texture(im.size,len(im.getbands()),im.tobytes())
        tx.build_mipmaps();tx.filter=(gl.LINEAR_MIPMAP_LINEAR,gl.LINEAR)
        tx.repeat_x=tx.repeat_y='turbulence' in file
        textures[file]=tx
    return textures[file]
def make(ob):
    me=ob.data;me.calc_loop_triangles()
    nv=len(me.vertices)
    pos=np.empty(nv*3,'f');me.vertices.foreach_get('co',pos)
    pos=pos.reshape(nv,3)
    norm=np.empty(nv*3,'f');me.vertices.foreach_get('normal',norm)
    uv=np.empty((nv,2),'f')
    if ob['kind']=='rock':
        uv[:,0]=pos[:,0]*.127+pos[:,1]*.073;uv[:,1]=pos[:,2]*.132+pos[:,1]*.068
    else:
        uvs=np.empty(len(me.loops)*2,'f');me.uv_layers.active.data.foreach_get('uv',uvs)
        vi=np.empty(len(me.loops),'i');me.loops.foreach_get('vertex_index',vi)
        uv[vi]=uvs.reshape(-1,2)
    idx=np.empty(len(me.loop_triangles)*3,'i');me.loop_triangles.foreach_get('vertices',idx)
    buf=ctx.buffer(np.column_stack((pos,norm.reshape(-1,3),uv)).astype('f').tobytes())
    return ctx.vertex_array(geo,[(buf,'3f 3f 2f','pos','norm','coord')],index_buffer=ctx.buffer(idx.tobytes()))
def init(res):
    global ctx,sky,geo,post,particles,skyplane,finish,airs,canvas,out,frame,items,textures,aspect
    aspect=res[0]/res[1];ctx=gl.create_standalone_context(require=330)
    print(ctx.info['GL_RENDERER'],res,flush=True)
    textures={};sky=new('screen','sky');geo=new('geometry','geometry');post=new('screen','post');particles=new('sparks','sparks')
    skyplane=full(sky);finish=full(post)
    seeds=ctx.buffer(np.random.default_rng(61).random((1700,4),dtype='f').tobytes())
    airs=ctx.vertex_array(particles,[(seeds,'4f/i','seed')])
    canvas=ctx.texture(res,4,dtype='f2');canvas.repeat_x=canvas.repeat_y=False
    frame=ctx.framebuffer([canvas],ctx.depth_renderbuffer(res))
    out=ctx.framebuffer([ctx.texture(res,4)])
    items=[[]for _ in stages]
    for ob in sc.objects:
        if 'kind' not in ob:continue
        t=ob['texture']
        items[ob['stage']].append((ob,make(ob),tex(t) if t else None))
    tex('assets/fx/turbulence.png').use(1)
    uniforms(sky,weather=1,arc=2,low=rgb(l['storm_colors'][0]),mid=rgb(l['storm_colors'][1]),high=rgb(l['storm_colors'][2]),night=rgb(l['world_dark_hex']),skyPower=l['crimson_sky_intensity'],haze=l['fog_density'])
    uniforms(geo,weather=1,tex=0,aspect=aspect,fstop=ca['f_stop'],haze=l['fog_density'],hot=rgb(ty['glow']),relief=cfg['assets']['relief'])
    uniforms(post,view=0,bloom=f['bloom'],grain=f['grain'],vignette=f['vignette'],exposure=2**(l['exposure_ev']*.53),blur=ca['motion_blur_shutter'])
    uniforms(particles,aspect=aspect,ash=f['embers'],rain=f['rain'])
    ctx.depth_func='<='
def render(i):
    t=i/fps
    sc.frame_set(i+1)
    j=max(k for k,st in enumerate(stages) if i>=round(fps*st[1]))
    label,start,end,origin=stages[j]
    camera=tuple(sc.camera.matrix_world.translation)
    cx,cy,cz=camera;pan=cx-origin
    focus=sc.camera.data.dof.focus_object.matrix_world.translation.y-cy
    red=smooth(b['storm']-.09,b['storm']+.29,t)
    big=b['swap'];hit=b['drop']
    flash=(pulse(t,b['white'])+pulse(t,b['stance']-.25)*.6+pulse(t,b['macro']-.01)*.95+pulse(t,b['canyon'])*.33+pulse(t,hit-.25)*.75+pulse(t,hit)*1.43+pulse(t,hit+1.37)*.31+pulse(t,big+.04)*1.15+pulse(t,big+1.07)*.48)*l['lightning_strength']*f['lightning']
    bolt=flash+red*.159*(.66+.34*math.sin(t*8.))
    frame.use();ctx.disable(gl.DEPTH_TEST|gl.BLEND);frame.clear(0,0,0,1)
    if j:
        tex('assets/fx/bolt%d.png'%(0 if j<7 else 1 if t<big-.6 else 2)).use(2)
        uniforms(sky,scroll=(pan*.012,(-cz+5)*.018),time=t,flash=flash,bolt=bolt,red=red)
        skyplane.render(vertices=3)
    ctx.enable(gl.BLEND);ctx.blend_func=gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA
    uniforms(geo,camera=camera,red=red,sweep=.5+.63*math.sin(2.07*t*l['sweeping_light_speed']),flash=flash,focus=focus)
    # Transparent surfaces draw far to near. The opaque rock meshes write true depth.
    def paint(ob,vao,tx):
        kind=ob['kind'];role={'cast':0,'hero':0,'rock':1,'fog':2,'letter':3,'title':4}[kind]
        alpha=power=1.;glint=-1.;wipe=2.;sub=0.
        if role==3:
            idx=ob['index'];count=len(p['subtitle_top'])
            if count==len(b['letters']):t0=b['letters'][idx];t1=b['letter_end'][idx]
            else:t0=idx*b['rise']/count;t1=(idx+1)*b['rise']/count
            if t<t0-1e-6 or t>=t1:return
            alpha=1.-max(0,(t-t0)/(t1-t0))**1.34
        if role==4:
            name=ob['lang'];sub=float('sub' in name)
            eng=name.startswith('en')
            if eng==(p['enable_tamil'] and i>=round(big*fps)):return
            wipe=(t-hit+.104)*5.86 if sub else (t-hit+.52)*1.94
            glint=(t-hit-.02)*ty['glint_speed']*.83 if t<big-1.15 else (t-big+.21)*ty['glint_speed']*.72
            if p['enable_tamil']:alpha=.63+.37*smooth(0,.1,abs(t-big))
        power=ob['power']
        rim=l['rim_intensity']*min(1.,power**2)
        if 'key' in ob:
            power*=l['face_key_intensity']
            if kind=='hero':power*=l['crimson_hero_key_boost']
        if kind=='hero':alpha=smooth(start,start+.58,t)
        if role==1:ctx.enable(gl.DEPTH_TEST)
        elif role==4:ctx.enable(gl.DEPTH_TEST)
        else:ctx.disable(gl.DEPTH_TEST)
        if tx:tx.use(0)
        uniforms(geo,steps=float(ob.get('slot')=='02'),distant=float(power<.52),role=role,opacity=alpha,power=power,rim=rim,hero=float(kind=='hero'),face=tuple(ob.get('uv_face',(.5,.23))),glint=glint,beat=wipe,subtitle=sub)
        if role==4:
            ctx.disable(gl.DEPTH_TEST)
            m=ob.matrix_world.copy();m.translation.z-=.056 if sub else .108
            m.translation.x+=.03
            uniforms(geo,role=5)
            geo['world'].write(np.array(m.transposed(),dtype='f').tobytes());vao.render()
            uniforms(geo,role=role)
            ctx.enable(gl.DEPTH_TEST)
        geo['world'].write(np.array(ob.matrix_world.transposed(),dtype='f').tobytes())
        vao.render()
    def order(it):
        ob=it[0];k=ob['kind']
        if k=='title':return -300
        return ob.matrix_world.translation.y-(2 if k=='rock' else 0)
    for ob,vao,tx in sorted(items[j],key=order,reverse=True):
        paint(ob,vao,tx)
    ctx.disable(gl.DEPTH_TEST)
    if j:
        ctx.blend_func=gl.ONE,gl.ONE
        uniforms(particles,t=t,pan=pan*.045,red=red,mode=0)
        airs.render(gl.TRIANGLE_STRIP,vertices=4,instances=900 if j==7 else 380)
        if j==2:
            if f['fireworks']:
                uniforms(particles,mode=1,burst=t-start-.27)
                airs.render(gl.TRIANGLE_STRIP,vertices=4,instances=min(1700,round(376*f['fireworks'])))
            uniforms(particles,mode=4,burst=(t-start)/(end-start))
            airs.render(gl.TRIANGLE_STRIP,vertices=4,instances=1)
        if j==3 and f['flare_trail']:
            uniforms(particles,mode=2,flare=(t-b['flare']+.47)*.83)
            airs.render(gl.TRIANGLE_STRIP,vertices=4,instances=min(1700,round(580*f['flare_trail'])))
        if j==5:
            uniforms(particles,mode=3)
            airs.render(gl.TRIANGLE_STRIP,vertices=4,instances=480)
    ctx.disable(gl.BLEND);canvas.build_mipmaps(0,6)
    out.use();canvas.use(0)
    fade=1-smooth(b['fade'],b['black'],t)
    if j==1:fade*=.11+.89*smooth(b['rise'],b['white'],t)
    if prev[0]==j and prev[1]==i-1:vel=((cx-prev[2])/focus,(cz-prev[3])/focus*aspect)
    else:vel=(0.,0.)
    prev[:]=[j,i,cx,cz]
    uniforms(post,fade=fade,flash=flash,time=t,intro=float(j==0),red=red,velocity=vel)
    finish.render(vertices=3)
    return out.read(components=4,alignment=1)
prev=[-1,-1,0,0]
if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:];mode=args[0]
    res=tuple(p['resolutions']['master_4k' if mode=='master' else 'preview'])
    init(res)
    startclock=time.monotonic()
    if mode=='stills':
        pts=[float(t) for t in args[1:]] or [0,2,3.87,5.67,5.96,6.17,6.9,7.63,8,9,9.7,10.6,12,12.95,14,15,15.38,16.7,18.45,19,19.42,19.8,21,22.05,22.5,22.75,23.5,24.6,26,26.45,27.5,28.92]
        for t in pts:
            data=render(round(t*fps))
            Image.frombytes('RGBA',res,data).convert('RGB').save('output/preview/%05d.png'%round(t*fps))
    else:
        cmd=pipe(cfg,res,mode)
        with open('logs/'+mode+'_ffmpeg.txt','w') as log:
            proc=sp.Popen(cmd,stdin=sp.PIPE,stderr=log)
            for i in range(sc.frame_end):
                data=render(i)
                proc.stdin.write(data)
                if i%60==0:print(f'{i}/{sc.frame_end}   {(i+1)/(time.monotonic()-startclock):.1f} fps',flush=True)
            proc.stdin.close()
            if proc.wait():raise RuntimeError('See FFmpeg log')
    print('Elapsed %.1fs'%(time.monotonic()-startclock))


