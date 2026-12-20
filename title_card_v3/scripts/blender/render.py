"""Headless OpenGL render pass running on Blender's evaluated scene."""
from pathlib import Path
import bpy,sys,os,json,math,time,subprocess as sp
import numpy as np
S=Path(__file__).resolve().parent;os.chdir(S.parents[1]);sys.path.insert(0,str(Path('cache/gpu').resolve()));sys.path.insert(0,str(S.parent));sys.path.insert(0,str(S))
import moderngl as gl
from PIL import Image
from post_compose import pipe
from materials_fx import rgb
face_band={'seat':(.236,.327),'shade':(.214,.291),'hand':(.155,.24),'suit':(.152,.234),'calm':(.151,.225),'shoulder':(.177,.25),'tower':(.145,.22)}
sc=bpy.context.scene
cfg=json.loads(Path('config.json').read_text(encoding='utf-8-sig'))
p=cfg['project'];l=cfg['lighting'];f=cfg['fx'];b=cfg['audio']['beats'];ca=cfg['camera'];ty=cfg['typography'];fps=p['fps']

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
        tx=ctx.texture(im.size,len(im.getbands()),im.tobytes())
        if im.mode=='L':tx.swizzle='RRR1'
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
    if ob['kind'] in ['rock','boot']:
        uv[:,0]=pos[:,0]*.127+pos[:,1]*.073;uv[:,1]=pos[:,2]*.132+pos[:,1]*.068
    else:
        uvs=np.empty(len(me.loops)*2,'f');me.uv_layers.active.data.foreach_get('uv',uvs)
        vi=np.empty(len(me.loops),'i');me.loops.foreach_get('vertex_index',vi)
        if ob['kind'] in ['cast','hero']:
            # Separate UV charts at the front/reverse boundary. Share geometric normals.
            assert len(vi)==3*len(me.polygons)
            iu=vi+(uvs[::2]>=.5).astype('i')*nv
            charts=np.zeros((nv*2,2),'f');charts[iu]=uvs.reshape(-1,2)
            buf=ctx.buffer(np.column_stack((np.tile(pos,(2,1)),np.tile(norm.reshape(-1,3),(2,1)),charts)).astype('f').tobytes())
            return ctx.vertex_array(geo,[(buf,'3f 3f 2f','pos','norm','coord')],index_buffer=ctx.buffer(iu.astype('i').tobytes()))
        uv[vi]=uvs.reshape(-1,2)
    idx=np.empty(len(me.loop_triangles)*3,'i');me.loop_triangles.foreach_get('vertices',idx)
    buf=ctx.buffer(np.column_stack((pos,norm.reshape(-1,3),uv)).astype('f').tobytes())
    return ctx.vertex_array(geo,[(buf,'3f 3f 2f','pos','norm','coord')],index_buffer=ctx.buffer(idx.tobytes()))
def init(res):
    global ctx,sky,geo,post,particles,skyplane,finish,airs,canvas,out,frame,items,textures,aspect
    global depth,shadowmap,shadowpass
    aspect=res[0]/res[1];ctx=gl.create_standalone_context(require=330)
    print(ctx.info['GL_RENDERER'],res,flush=True)
    textures={};sky=new('screen','sky');geo=new('geometry','geometry');post=new('screen','post');particles=new('sparks','sparks')
    skyplane=full(sky);finish=full(post)
    seeds=ctx.buffer(np.random.default_rng(61).random((5100,4),dtype='f').tobytes())
    airs=ctx.vertex_array(particles,[(seeds,'4f/i','seed')])
    canvas=ctx.texture(res,4,dtype='f2');canvas.repeat_x=canvas.repeat_y=False
    depth=ctx.depth_texture(res);depth.compare_func='';depth.filter=(gl.NEAREST,gl.NEAREST)
    shadowmap=ctx.depth_texture((4096,4096));shadowmap.compare_func='';shadowmap.repeat_x=shadowmap.repeat_y=False
    shadowpass=ctx.framebuffer(depth_attachment=shadowmap)
    frame=ctx.framebuffer([canvas],depth)
    out=ctx.framebuffer([ctx.texture(res,4)])
    items=[];geometry={}
    for ob in sc.objects:
        if 'kind' not in ob or ob['kind']=='fog':continue
        t=ob['texture']
        if ob.data.name not in geometry:geometry[ob.data.name]=make(ob)
        items.append((ob,geometry[ob.data.name],tex(t) if t else None))
    tex('assets/fx/turbulence.png').use(1)
    uniforms(sky,weather=1,arc=2,low=rgb(l['storm_colors'][0]),mid=rgb(l['storm_colors'][1]),high=rgb(l['storm_colors'][2]),night=rgb(l['world_dark_hex']),skyPower=l['crimson_sky_intensity'],haze=l['fog_density'])
    uniforms(geo,sun=4,lens=ca['lens']/36,weather=1,tex=0,aspect=aspect,fstop=ca['f_stop'],haze=l['fog_density'],hot=rgb(ty['glow']),relief=cfg['assets']['relief'],faceLift=cfg['assets']['face_lift'],soften=cfg['assets']['face_smooth_strength'])
    uniforms(post,view=0,depth=3,weather=1,haze=l['fog_density'],px=(1/res[0],1/res[1]),bloom=f['bloom'],grain=f['grain'],vignette=f['vignette'],exposure=2**(l['exposure_ev']*.53),blur=ca['motion_blur_shutter'])
    uniforms(particles,aspect=aspect,ash=f['embers'])
    ctx.depth_func='<='
    shadowpass.use();shadowpass.clear(depth=1.0);ctx.enable(gl.DEPTH_TEST)
    uniforms(geo,shadow=1)
    for ob,vao,tx in items:
        k=ob['kind']
        if k in ('title','letter'):continue
        if tx:tx.use(0)
        uniforms(geo,role=0 if k in ('cast','hero') else 1)
        geo['world'].write(np.array(ob.matrix_world.transposed(),dtype='f').tobytes())
        vao.render()
    uniforms(geo,shadow=0)
    shadowmap.use(4)
    uniforms(particles,lens=ca['lens']/36)
    items.sort(key=lambda a:dict(rock=0,fabric=1,boot=1,cast=2,hero=2,title=3,letter=4)[a[0]['kind']])
def render(i):
    t=i/fps
    sc.frame_set(i+1)
    j=int(t>=b['rise'])
    start=b['storm']
    transform=sc.camera.matrix_world
    view=np.array(transform.inverted().transposed(),dtype='f').tobytes()
    geo['view'].write(view);particles['view'].write(view)
    post['basis'].write(np.array(transform.to_3x3().transposed(),dtype='f').tobytes())
    camera=tuple(transform.translation)
    cx,cy,cz=camera
    focus=sc.camera.data.dof.focus_distance
    red=smooth(start-.66,start+.47,t)
    big=b['swap'];hit=b['drop']
    flash=(pulse(t,b['white'])+pulse(t,b['stance']-.25)*.6+pulse(t,19.2)*.58+pulse(t,12.35)*.28+pulse(t,hit-.25)*.75+pulse(t,hit)*1.43+pulse(t,hit+1.37)*.31+pulse(t,big+.04)*1.15+pulse(t,big+1.07)*.48)*l['lightning_strength']*f['lightning']
    bolt=flash+red*.27*(.66+.34*math.sin(t*8.))
    frame.use();ctx.disable(gl.DEPTH_TEST|gl.BLEND);frame.clear(0,0,0,1)
    if j:
        tex('assets/fx/bolt%d.png'%(0 if t<start-.81 else 1 if t<big-.6 else 2)).use(2)
        uniforms(sky,scroll=(cx*.006-sc.camera.rotation_euler.z*.49,(-cz+5)*.004-(sc.camera.rotation_euler.x-1.570796)*.84),time=t,flash=flash,bolt=bolt,red=red)
        skyplane.render(vertices=3)
    ctx.enable(gl.BLEND);ctx.blend_func=gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA
    uniforms(geo,clock=t,camera=camera,red=red,sweep=.5+.63*math.sin(2.07*t*l['sweeping_light_speed']),flash=flash,focus=focus)
    # Opaque and masked objects share depth. Particles sample depth without replacing it.
    def paint(ob,vao,tx):
        kind=ob['kind'];role={'cast':0,'hero':0,'rock':1,'fog':2,'letter':3,'title':4,'fabric':6,'boot':7}[kind]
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
        if kind=='hero':power*=1.045-.045*red
        if ob.get('reprise'):
            power*=.91+.15*red
            alpha*=smooth(18.42,19.29,t) if ob['slot']=='shoulder' else smooth(15.,16.75,t)
            if alpha<=.001:return
        if ob.get('reprise') and t<=15.:return
        ctx.enable(gl.DEPTH_TEST)
        if tx:tx.use(0)
        uniforms(geo,portraitGain=l.get("portrait_exposure",{}).get(ob.get("slot"),1.),band=face_band.get(ob.get('slot'),(.16,.24)),feet=.16,steps=float(ob.get('slot')=='hand'),distant=float(power<.52),role=role,opacity=alpha,power=power,rim=rim,hero=float(kind=='hero'),face=tuple(ob.get('face',(.5,.23))),glint=glint,beat=wipe,subtitle=sub)
        if role==4:
            ctx.disable(gl.DEPTH_TEST)
            m=ob.matrix_world.copy();m.translation.z-=.026 if sub else .049
            m.translation.x+=.014
            uniforms(geo,role=5)
            geo['world'].write(np.array(m.transposed(),dtype='f').tobytes());vao.render()
            uniforms(geo,role=role)
            ctx.enable(gl.DEPTH_TEST)
        geo['world'].write(np.array(ob.matrix_world.transposed(),dtype='f').tobytes())
        vao.render()
    for ob,vao,tx in items:
        kind=ob['kind']
        if (kind=='letter')==bool(j):continue
        if kind=='title' and t<start:continue
        if kind in ['rock','cast','boot','fabric'] and ob.name!='Continuous valley floor':
            if ob.location.y < cy-11:continue
        paint(ob,vao,tx)
    if j:
        ctx.enable(gl.DEPTH_TEST);ctx.blend_func=gl.ONE,gl.ONE
        frame.depth_mask=False
        uniforms(particles,t=t,red=red)
        airs.render(gl.TRIANGLE_STRIP,vertices=4,instances=5100)
        frame.depth_mask=True
    ctx.disable(gl.DEPTH_TEST|gl.BLEND)
    canvas.build_mipmaps(0,6)
    out.use();canvas.use(0);depth.use(3)
    fade=1-smooth(b['fade'],b['black'],t)
    if j:fade*=smooth(b['rise'],b['white']-.12,t)
    if prev[0]==j and prev[1]==i-1:vel=((cx-prev[2])/focus,(cz-prev[3])/focus*aspect)
    else:vel=(0.,0.)
    prev[:]=[j,i,cx,cz]
    uniforms(post,fade=fade,flash=flash,time=t,intro=float(j==0),red=red,velocity=vel,camera=camera,focus=focus)
    finish.render(vertices=3)
    return out.read(components=4,alignment=1)
prev=[-1,-1,0,0]
if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:];mode=args[0]
    res=tuple(p['resolutions']['master_4k' if mode in ('master','inspect') else 'preview'])
    init(res)
    startclock=time.monotonic()
    if mode in ('stills','inspect'):
        pts=[float(t) for t in args[1:]] or [0,2,6.98,7.63,8,9,9.4,9.8,10,11,12,12.8,13.5,14,14.5,15,15.4,16,16.5,17,17.45,17.8,18,18.22,18.75,19.25,20,21,21.85,22.4,22.75,23.6,24.8,26.1,26.6,27.5,28.7]
        for t in pts:
            data=render(round(t*fps))
            dst='cache/inspect_%05d.png' if mode=='inspect' else 'output/preview/%05d.png'
            Image.frombytes('RGBA',res,data).convert('RGB').save(dst%round(t*fps))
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



