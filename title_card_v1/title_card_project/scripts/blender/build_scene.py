import bpy,sys,os,json,random,math
from pathlib import Path
here=Path(__file__).resolve().parent;os.chdir(here.parents[1]);sys.path.insert(0,str(here))
from environment import *
from particles_vfx import *
def read(path):return json.loads(Path(path).read_text(encoding='utf-8-sig'))
cfg=read('config.json');p=cfg['project'];b=cfg['audio']['beats'];l=cfg['lighting'];a=cfg['assets'];fps=p['fps']
files={v['slot']:v for v in read('assets/assets_manifest.json').values() if v['status']=='kept'}
def tag(o,kind,tex='',power=1):
    o['stage']=stage;o['kind']=kind;o['texture']=tex;o['power']=power;return o
def actor(n,x,y,top,h,power=1,rock=True,main=False):
    slot=n if isinstance(n,str) else a['walkthrough_slots'][n-1]
    path=f'assets/cutouts/{slot}.png';mat=image_mat(path,glow=.84 if main else .63)
    meta=files[slot];u,v=meta['face_uv'];x1,y1,x2,y2=meta['crop'];w=h*(x2-x1)/(y2-y1)
    name='%s / %s • %s'%(label,slot,meta['role'])
    obj=tag(panel(name,groups[2 if stage==7 else 1],(origin+x,y,top-h*.5),w,h,mat,.13),'hero' if main else 'cast',path,power)
    obj['uv_face']=(u,v);obj['slot']=slot
    if cfg['camera']['billboard']:
        tr=obj.constraints.new('DAMPED_TRACK');tr.target=scene.camera;tr.track_axis='TRACK_NEGATIVE_Y';tr.influence=cfg['camera']['billboard_strength']
        lim=obj.constraints.new('LIMIT_ROTATION');angle=math.radians(cfg['camera']['billboard_limit_degrees'])
        for ax,cap in zip('xyz',[angle*.28,0.,angle]):
            setattr(lim,'use_limit_'+ax,True);setattr(lim,'min_'+ax,-cap);setattr(lim,'max_'+ax,cap)
    if power>.53:
        key,edge=studio(name,groups[4],origin+x+w*(u-.5),y,top-v*h,h,l,stage==7)
        obj['key']=key.name;obj['edge']=edge.name
    if rock:
        offset=.10 if slot=='02' else .23
        crag(x,y-.47,top-h*(1-offset),max(w*1.37,h*.9),max(4,h*.68))
    return obj
def crag(x,y,z,w,h):
    global serial
    serial+=1
    return tag(cliff(groups[0],stone,'Scarp %03d'%serial,origin+x,y,z,w,h,serial*227),'rock')
def build():
    global groups,stage,label,origin,stone,serial
    serial=0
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
    if scene.world.node_tree:scene.world.node_tree.nodes.get('Background').inputs[0].default_value=(*scene.world.color,1)
    stone=slate();rng=random.Random(88)
    names=['Letters','Steps','Horizon','Signal','Vigil','Reflection','Pass','Thunder']
    ts=[0]+[b[k]for k in ('rise','sky','glide','stance','macro','canyon','storm','end')]
    stages=[(name,ts[j],ts[j+1],j*130)for j,name in enumerate(names)]
    scene['stages']=json.dumps(stages);rig(groups[6],cfg,stages)
    for stage,(label,start,end,origin) in enumerate(stages):
        if stage==0:
            count=len(p['subtitle_top'])
            auto=count!=len(b['letters'])
            starts=[k*b['rise']/count for k in range(count)] if auto else b['letters']
            ends=starts[1:]+[b['rise']] if auto else b['letter_end']
            for i,t in enumerate(starts):
                path='assets/fx/letter%d.png'%i
                mat=image_mat(path,glow=1.2);im=next(n.image for n in mat.node_tree.nodes if n.type=='TEX_IMAGE')
                x=((.5+(i-(count-1)/2)*.85/count if count!=6 else [.149,.287,.429,.574,.714,.857][i])-.5)*23.53
                ob=tag(panel('Crimson %02d'%i,groups[3],(x,0,4.96),2.05*im.size[0]/im.size[1],2.05,mat),'letter',path);ob['index']=i
                keys(ob,'scale',[(t-1/fps,(0,0,0)),(t,(1,1,1)),(ends[i]-1/fps,(1,1,1)),(ends[i],(0,0,0))],fps)
                keys(mat.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'],'default_value',[(t,1.35),(ends[i],0)],fps)
            continue
        red=stage==7
        sky,bs=pbr(label+' • sky',(.04,.05,.07),0,.6)
        bs.inputs['Emission Color'].default_value=(.45,.004,.008,1) if red else (.045,.061,.092,1)
        bs.inputs['Emission Strength'].default_value=.86
        tex=node(sky.node_tree,'TexImage',-640,0);tex.image=bpy.data.images.load(str(Path('assets/fx/turbulence.png').resolve()),check_existing=True)
        sky.node_tree.links.new(tex.outputs['Color'],bs.inputs['Emission Strength'])
        panel(label+' • backdrop',groups[0],(origin,36,5),99,44,sky)
        ash(groups[5],stage,origin,start,end,fps)
        if stage in [1,4,6,7]:
            storm(groups[5],stage,origin,{1:b['white'],4:start,6:start,7:b['drop']}[stage],1 if red else 0,fps)
            if red:storm(groups[5],stage,origin,b['swap'],2,fps)
        for i,depth in enumerate([15,5,-3]):
            path='assets/fx/veil%d.png'%(i%2)
            mat=image_mat(path,glow=.45)
            ob=tag(panel(label+' • mist %d'%i,groups[5],(origin,depth,1.55+i*.38),58-9*i,8-i,mat),'fog',path)
            keys(ob,'location',[(start,(origin-3,depth,1.5+i*.36)),(end,(origin+2,depth,2+i*.3))],fps)
        sweep=light(label+' • travelling key',groups[4],(origin-8,-6,10),(origin-8,0,4),790,(1,.33,.25) if red else (.76,.84,1),4)
        keys(sweep,'location',[(start,(origin-9,-6,10)),(end,(origin+11,-6,9))],fps)
        if stage!=5:
            for j in range(9):
                xx=(j-4)*6+rng.uniform(-1.2,1.2);yy=rng.uniform(13,22);zz=rng.uniform(1.3,4.5)
                crag(xx,yy,zz,rng.uniform(10,16),8)
                if not red and j%2==0:actor(rng.choice([4,5,6,7,9,11,13]),xx,yy,zz+3.9,4.6,.38,False)
            if not red:
                for j in range(16):actor(rng.choice([4,5,6,7,9,11,13]),rng.uniform(-18,18),rng.uniform(10,14),rng.uniform(2.1,3.38),rng.uniform(1.9,3.2),.31,False)
        if stage==1:
            actor(13,-9.5,4,8.28,7.5,.88);actor(6,-5.7,6,6.97,5.6,.78);actor(11,8.1,1,8.63,9.1)
            actor(2,-.5,0,8.58,9.08,.97);crag(5.1,-2,2.77,4.3,5);crag(-5,-10,1.6,10,5);crag(7,-8,1.65,11,6)
        if stage==2:
            actor(9,-11,1.6,8.45,8.58);actor(11,-3.72,0,8.72,8.5)
            actor(13,2.1,3.6,9.51,8.54,1.08);actor(4,9.2,-.64,8.14,8.62)
            actor(6,15,6,7.2,6.5,.68);crag(2,-9,.65,13,5)
        if stage==3:
            actor(14,-7,0,8.68,9.15,1.1);actor(9,-.48,2.8,8.47,7.82,1.02)
            actor(3,6.42,-.4,8.32,8.25,1.15);actor(5,13.5,5,7.13,6.6,.74)
            crag(-4,-7,1.68,9,5);crag(8,-8,1.61,11,5)
        if stage==4:
            actor(5,-9.2,1,8.35,9);actor(7,.14,0,9.02,9.5,.90);actor(6,8.55,2.2,8.64,8.21)
            actor(10,-5.1,-2,5.99,6.99,.88);crag(3,-8,1.2,9,4)
        if stage==5:actor(a['macro_shot'],-1.85,0,14.6,21.65,1.1,False)
        if stage==6:
            actor(1,-7.75,-1,7.58,7.9,1.12);actor(8,7.53,-1,8.24,9.15,1.02)
            actor(2,0,2.8,8.71,6.32,1.1);crag(0,1.76,3.89,11,8);crag(-6,-6,1.8,12,6);crag(6,-6,1.83,12,6)
        if stage==7:
            height=18.7*a['finale_hero_scale'];shift=(height-18.7)*.5
            hero=actor(a['finale_hero'],.45,4,10.42,height,1,False,True)
            keys(hero,'location',[(start,(origin+.45,4,-6-shift)),(b['drop'],(origin+.45,4,.29-shift)),(start+1.94,(origin+.45,4,.89-shift)),(start+3.15,(origin+.45,4,1.13-shift)),(end,(origin+.45,4,1.37-shift))],fps);smooth(hero)
            for f,args in zip(a['finale_flank_slots'],[(-10.85,2,6.5,6.9,.9),(10.25,1.5,6.76,7.47,.9),(-5.15,-1,2.7,3.7,.89),(0,-2,2.84,4.3,.92),(5.24,-1,2.68,3.65,.91),(-8.74,-3,3.37,4.95,.78),(8.76,-3,3.37,4.9,.8)]):actor(f,*args)
            for j in range(7):
                h=.39+.16*(j-3)**2+rng.uniform(-.12,.13)
                crag((j-3)*3.46,-2.1,h,6.9,3.9)
            crag(-11,2,3.64,9,5);crag(11,2,3.21,9,5)
            metal,bs=pbr('Polished copper sides',(.285,.128,.097),.78,.24)
            gl=light('Specular sweep',groups[4],(origin,-3,7),(origin,0,4),445,(1,.81,.65),2.5)
            keys(gl,'location',[(start,(origin-12,-3,6)),(start+1.45,(origin+13,-3,6)),(b['swap']-.8,(origin-11,-3,6)),(b['swap']+.9,(origin+12,-3,6))],fps)
            for n,w,h,z in [('en',14.71,2.68,4.56),('ensub',5.33,.58,6.48),('ta',11.15,3.04,4.46),('tasub',4.39,.94,6.76)]:
                eng=n.startswith('en')
                if not eng and not p['enable_tamil']:continue
                z+=cfg['typography']['finale_title_z_offset']
                path='assets/fx/'+n+'.png'
                obj=tag(title(n+' / '+label,groups[3],(origin,0,z),w,h,image_mat(path,True,.75,False),metal,read('assets/fx/'+n+'.json'),cfg['typography']),'title',path)
                obj['lang']=n;obj['wh']=(w,h)
                t=b['swap'];zero=(0,0,0);one=(1,1,1)
                keys(obj,'scale',([(start,zero),(b['drop'],one)]+([(t-1/fps,one),(t,zero)] if p['enable_tamil'] else [])) if eng else [(t-1/fps,zero),(t,one)],fps)
    scene.frame_set(1+round(fps*25))
    for area in bpy.context.screen.areas:
        if area.type=='VIEW_3D':
            area.spaces.active.region_3d.view_perspective='CAMERA';area.spaces.active.clip_end=2000
            area.spaces.active.shading.color_type='TEXTURE';area.spaces.active.overlay.show_overlays=False
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=str(Path('blender_project/title_card_master.blend').resolve()))
if __name__=='__main__':build()

