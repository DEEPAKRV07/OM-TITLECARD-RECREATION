"""One set, one camera. All coordinates in world space, with +Y down the canyon."""
import bpy,sys,os,json,random,math
from pathlib import Path
here=Path(__file__).resolve().parent;os.chdir(here.parents[1]);sys.path[:0]=[str(here),str(Path('cache/gpu').resolve())]
from environment import *
from particles_vfx import *
def read(f):return json.loads(Path(f).read_text(encoding='utf-8-sig'))
cfg=read('config.json');p=cfg['project'];b=cfg['audio']['beats'];l=cfg['lighting'];a=cfg['assets'];fps=p['fps']
files=read('assets/atelier/registration.json')
def tag(o,kind,tex='',power=1):
    o['kind']=kind;o['texture']=tex;o['power']=power
    return o
sculptures={}
def solid(slot,path):
    if slot in sculptures:return sculptures[slot]
    d=np.load('assets/meshes/'+slot+'.npz')
    v,tri,uv,rev=[d[k] for k in ['positions','indices','uv','back']]
    m=bpy.data.meshes.new(slot+' • solid')
    m.vertices.add(len(v));m.vertices.foreach_set('co',v.ravel())
    m.loops.add(tri.size);m.loops.foreach_set('vertex_index',tri.ravel())
    m.polygons.add(len(tri));m.polygons.foreach_set('loop_start',np.arange(len(tri),dtype=np.int32)*3)
    m.update(calc_edges=True)
    m.polygons.foreach_set('use_smooth',np.ones(len(tri),bool))
    st=uv[tri].copy()
    st[:,:,0]=(np.clip(st[:,:,0],.0003,.9997)+rev[:,None])*.5
    m.uv_layers.new(name='Silver | front and reverse').data.foreach_set('uv',st.astype('f').ravel())
    m.materials.append(image_mat(path,glow=.49,transparent=False))
    sculptures[slot]=m
    return m
def actor(slot,x,y,top,h,power,late=False):
    hero=slot==a['finale_hero'];info=files[slot];path=f'assets/meshes/{slot}.png'
    if a.get('portrait_overrides',{}).get(slot):path=f'assets/variants/{slot}.png'
    ob=tag(put(slot+(' • ridge' if late else ' • sculpture'),solid(slot,path),groups[2 if hero else 1],(x,y,top-h)),'hero' if hero else 'cast',path,power)
    ob.scale=(h,h,h)
    angle=cfg['sculpture']['yaws'][slot]
    ob.rotation_euler.z=math.radians(angle)
    ob['reprise']=late;ob['face']=info['uv'];ob['slot']=slot
    ob['person_height']=h;ob['source']=info['source']
    ob['closed']=read('assets/meshes/'+slot+'.json')['closed']
    if cfg['camera'].get('billboard',False) and not hero:
        # Optional small damped yaw for a different rail. Keep each solid planted.
        samples=[]
        for sec,cx,cy,*rest in cfg['camera']['rail']:
            desired=math.degrees(math.atan2(cx-x,max(8.,y-cy)))
            yaw=angle+3.5*math.tanh((desired-angle)/15.)
            samples.append((sec,(0.,0.,math.radians(yaw))))
        keys(ob,'rotation_euler',samples,fps)
        smooth(ob)
    key,rim=studio(slot,groups[4],x,y,top-h*info['uv'][1],h,l,hero)
    key.data.use_shadow=True;rim.data.use_shadow=True
    ob['key']=key.name;ob['edge']=rim.name
    return ob
def titles():
    metal,_=pbr('Oxidised bronze edges',(.28,.12,.07),.79,.28)
    from camera_rig import curves
    positions={cr.array_index:cr for cr in curves(scene.camera) if cr.data_path=='location'}
    for n,w,h,z in [('en',14.71,2.68,4.56),('ensub',5.33,.58,6.48),('ta',11.15,3.04,4.46),('tasub',4.39,.94,6.76)]:
        eng=n.startswith('en')
        if not eng and not p['enable_tamil']:continue
        z=9.79+(z+cfg['typography']['finale_title_z_offset']-5)*.526;w*=.502;h*=.502
        path='assets/fx/'+n+'.png'
        obj=tag(title(n+' • metal',groups[3],(0,87.25,z),w,h,image_mat(path,True,.75,False),metal,read('assets/fx/'+n+'.json'),cfg['typography']),'title',path)
        obj['lang']=n
        t=b['swap'];zero=(0,0,0);one=(1,1,1)
        # Dolly away from the title. Preserve its optical weight as the valley enters frame.
        from camera_rig import curves
        for frame in range(round(b['storm']*fps)-1,scene.frame_end):
            sec=frame/fps
            camera=scene.camera
            distance=87.25-positions[1].evaluate(frame+1)
            wide=min(1.,max(0.,(distance-10.55)/12.7))
            scale=distance/10.55*(1.-.29*wide)
            reveal=min(1.,max(0.,(sec-b['storm'])/(b['drop']-b['storm'])))
            scale*=reveal*reveal*(3-2*reveal)
            if eng==(p['enable_tamil'] and frame>=round(t*fps)):scale=0
            obj.scale=(scale,)*3
            obj.location.z=positions[2].evaluate(frame+1)+(z-10.04)*distance/10.55+wide*(.058 if 'sub' in n else .093)*distance
            obj.keyframe_insert(data_path='scale',frame=1+frame)
            obj.keyframe_insert(data_path='location',frame=1+frame)
        for ch in curves(obj):
            for kp in ch.keyframe_points:kp.interpolation='LINEAR'
    gl=light('Grazing reflection',groups[4],(-12,80,8),(0,85,4),485,(1,.72,.48),3)
    keys(gl,'location',[(b['storm'],(-12,80,7)),(23.95,(12,80,6)),(b['swap']-.7,(-11,80,6)),(27.65,(13,80,6))],fps)
    # A camera-local black curtain and letters preserve the original overture while travelling.
    cover,bs=pbr('Overture black',(0,0,0),0,1)
    bs.inputs['Specular IOR Level'].default_value=0
    cover_ob=panel('Overture • curtain',groups[3],(0,0,-1.21),1.4,.66,cover)
    cover_ob.parent=scene.camera;cover_ob.rotation_euler.x=-math.pi/2
    keys(cover_ob,'scale',[(b['rise']-1/fps,one),(b['rise'],zero)],fps)
    count=len(p['subtitle_top']);auto=count!=len(b['letters'])
    starts=[k*b['rise']/count for k in range(count)] if auto else b['letters']
    ends=starts[1:]+[b['rise']] if auto else b['letter_end']
    for i,t in enumerate(starts):
        path='assets/fx/letter%d.png'%i
        mat=image_mat(path,glow=1.2);im=next(n.image for n in mat.node_tree.nodes if n.type=='TEX_IMAGE')
        x=(.5+(i-(count-1)/2)*.85/count if count!=6 else [.149,.287,.429,.574,.714,.857][i])-.5
        ob=tag(panel('Crimson %02d'%i,groups[3],(x,-.002,-1),.087*im.size[0]/im.size[1],.087,mat),'letter',path)
        ob['index']=i;ob.parent=scene.camera;ob.rotation_euler.x=-math.pi/2
        keys(ob,'scale',[(t-1/fps,zero),(t,one),(ends[i]-1/fps,one),(ends[i],zero)],fps)
        keys(mat.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'],'default_value',[(t,1.35),(ends[i],0)],fps)
def rocks():
    global serial
    rng=random.Random(65);serial=0;stone=slate()
    valley(groups[0],stone,a['cast']+a['finale_flank_slots'])
    def add(x,y,z,rx,ry,rz,r=0.):
        global serial
        serial+=1
        boulder(groups[0],stone,serial,(x,y,z),(rx,ry,rz),r,serial*373)
    for j in range(146):
        side=rng.choice([-1,1]);x=side*rng.uniform(7.2,28)
        y=rng.uniform(4,114);r=min(abs(x)*.35,rng.uniform(1.35,6.15))
        if 74<y<88 and abs(x)<13:x+=side*6
        add(x,y,rng.uniform(-2.4,.37),r,r*.81,r*rng.uniform(.87,1.79),rng.uniform(-.64,.64))
    for j in range(56):
        y=rng.uniform(3,74)
        x=1.1*math.sin(y*.17)+rng.choice([-1,1])*rng.uniform(3.7,7.5)
        r=rng.uniform(.45,1.42)
        add(x,y,-1.1,r,r*.82,r*1.13,rng.uniform(-.64,.64))
    for slot,x,y,top,h,_ in a['cast']+a['finale_flank_slots']:
        foot=top-h
        if slot=='seat':
            add(x+.076*h,y+.169*h,foot-.036*h,.245*h,.205*h,.426*h,-.11)
            add(x-.1*h,y-.02*h,foot-.243*h,.414*h,.295*h,.265*h,.08)
            add(x-.13*h,y-.282*h,foot-.128*h,.19*h,.18*h,.157*h,.08)
        else:
            add(x,y,foot-.242*h,.322*h,.252*h,.259*h,-.07)
            add(x-.12*h,y-.124*h,foot-.180*h,.146*h,.122*h,.207*h,.28)
            if slot=='shade':add(x-.215*h,y-.22*h,foot+.008*h,.213*h,.168*h,.203*h,.19)
        if y>70:
            add(x,y+.6,foot-2.55,1.82,1.91,2.55,.15)
    # Key the two top faces to the actual instep and forefoot heights on the sculpture.
    def step(center,width,height,slope,seed):
        rng=np.random.default_rng(seed)
        r,theta=np.mgrid[0:1:27j,0:2*math.pi:70j]
        grain=noise(5*np.sin(theta),r*3,seed)
        radius=r*(1+.061*np.cos(5*theta+seed)+.09*grain)
        x=width*radius*np.sign(np.cos(theta))*np.abs(np.cos(theta))**.57
        y=1.51*radius*np.sign(np.sin(theta))*np.abs(np.sin(theta))**.75
        z=height+slope*x+.018*noise(x*6,y*6,5)+.18*grain*r**2-3.25*np.maximum(0,(r-.71)/.29)**1.95
        # Broaden the fractured toe ledge into the cliff, keeping its contact patch level.
        if seed==734:
            fringe=np.clip((r-.53)*2.17,0.,1.)
            x+=fringe*(.45+.41*np.sin(theta*3+.65)+.17*np.cos(theta*6))
            y+=fringe*(.35*np.sin(theta*4+1.75)+.31*grain)
            z+=fringe*(.35*grain-.43+.24*np.cos(theta*3))
        x+=.125*np.sin(z*4+seed)*r**4
        y+=.235*noise(z*4,x*3,seed)*r**2
        pts=np.dstack((x,y,z)).reshape(-1,3).tolist()
        tag(mesh('Profile footing '+str(seed),groups[0],(center,89.45 if seed==734 else 88.48,0),pts,grid(70,27),stone),'rock')
    step(-.48,2.37,.919,-.18,219)
    step(1.74,1.55,1.956,-.008,734)
    add(2.68,89.38,-.27,1.69,1.58,1.97,-.45)
    add(-1.53,88.94,-1.14,2.1,1.48,1.71,-.29)
    add(1.89,89.1,-.27,1.28,1.5,1.67,.2)
    for i in range(16):
        sign=-1 if i%2 else 1
        add(sign*rng.uniform(9.7,13.5),rng.uniform(74,96),rng.uniform(-.6,1.2),2.8,2.58,rng.uniform(1.84,3.68),rng.uniform(-.62,.64))
    add(-3.41,1,.7,3.5,2.1,1.96,-.32);add(3.3,3.1,-.03,3.4,2.4,2.65,.12)
    for j in range(13):
        x=(j-6)*2.4
        add(x,83+rng.uniform(-1.8,1.8),-2.4,3.69,2.5,2.43+.013*x*x,rng.uniform(-.85,.85))
    from footholds import bedrock
    bedrock(groups[0],groups[1],stone)
def build():
    global groups
    bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
    for c in list(bpy.data.collections):bpy.data.collections.remove(c)
    groups=[]
    for name in ['01_Environment','02_Characters_Act2','03_Hero_Finale','04_Title_3D','05_Lights','06_VFX','07_Cameras']:
        g=bpy.data.collections.new(name);scene.collection.children.link(g);groups.append(g)
    scene.render.engine='BLENDER_EEVEE' if bpy.app.version>=(5,0,0) else 'BLENDER_EEVEE_NEXT'
    scene.render.resolution_x,scene.render.resolution_y=p['resolutions']['master_4k'];scene.render.resolution_percentage=100
    scene.render.fps=fps;scene.frame_end=round(b['end']*fps);scene.frame_start=1
    scene.render.use_motion_blur=True;scene.render.motion_blur_shutter=cfg['camera']['motion_blur_shutter']
    scene.view_settings.view_transform='AgX';scene.view_settings.look=l['color_management_look'];scene.view_settings.exposure=l['exposure_ev']
    scene.world.color=tuple(v**2 for v in rgb(l['world_dark_hex']))
    scene.world.node_tree.nodes.get('Background').inputs[0].default_value=(*scene.world.color,1)
    rail(groups[6],cfg)
    for entry in a['cast']:actor(*entry)
    for entry in a['finale_flank_slots']:actor(*entry,late=True)
    h=11.6*a['finale_hero_scale']
    actor(a['finale_hero'],.19,89,12.27,h,1.01)
    rocks();titles()
    sky,bs=pbr('Storm sky',(.01,.009,.008),0,.68)
    tex=node(sky.node_tree,'TexImage',-620,10);tex.image=bpy.data.images.load(str(Path('assets/fx/turbulence.png').resolve()),check_existing=True)
    sky.node_tree.links.new(tex.outputs[0],bs.inputs['Emission Strength'])
    keys(bs.inputs['Emission Color'],'default_value',[(21.3,(.15,.19,.26,1)),(22.74,(.74,.018,.023,1))],fps)
    panel('Atmospheric horizon',groups[0],(0,155,6),240,120,sky)
    for j,y in enumerate([8,21,32,47,57,76,94]):
        path='assets/fx/veil%d.png'%(j%2)
        fog=tag(panel('Valley mist %d'%j,groups[5],(-5,y,1),42,6,image_mat(path,glow=.28)),'fog',path)
        keys(fog,'location',[(0,(-6,y,1.2)),(29.8,(6,y,1.73))],fps)
    for j,t in enumerate([b['white'],15.19,19.2,b['drop'],b['swap']]):
        storm(groups[5],j,0,t,0 if j<3 else j-2,fps)
        bolt=list(groups[5].objects)[-1];bolt.location.y=110;bolt.location.z=7
    for j,y in enumerate([16,35,55,79]):
        ash(groups[5],7 if j==3 else j,0,0,b['end'],fps)
        ob=list(groups[5].objects)[-1];ob.delta_location.y=y
    scene.frame_set(1501)
    for area in bpy.context.screen.areas:
        if area.type=='VIEW_3D':
            area.spaces.active.region_3d.view_perspective='CAMERA';area.spaces.active.clip_end=2000
            area.spaces.active.shading.color_type='TEXTURE';area.spaces.active.overlay.show_overlays=False
    bpy.context.preferences.filepaths.save_version=0;bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=str(Path('blender_project/title_card_master.blend').resolve()))
if __name__=='__main__':build()

