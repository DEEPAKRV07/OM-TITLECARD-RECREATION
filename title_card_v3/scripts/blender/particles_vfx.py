from camera_rig import *
import random,json
def storm(grp,stage,x,when,variant,fps):
    name='Fork %d • %s'%(variant,stage)
    data=bpy.data.curves.new(name,'CURVE');data.dimensions='3D';data.bevel_depth=.019;data.bevel_resolution=0
    for r,pts in json.load(open('assets/fx/arc%d.json'%variant)):
        s=data.splines.new('POLY');s.points.add(len(pts)-1)
        for i,(p,(u,v)) in enumerate(zip(s.points,pts)):
            p.co=((u-.5)*49,.43*math.sin(u*12),(0.5-v)*21,1);p.radius=r*(1-.75*i/len(pts))
    bolt=put(name,data,grp,(x,26,5))
    mat,p=pbr(name,(1,.66,.43),0,.4);p.inputs['Emission Color'].default_value=(1,.86,.77,1);p.inputs['Emission Strength'].default_value=5;data.materials.append(mat)
    keys(bolt,'scale',[(when+a,(s,s,s))for a,s in [(-.08,0),(0,1),(.25,1),(.31,0)]],fps)
def ash(grp,stage,x,beg,end,fps):
    rng=random.Random(240+stage);name='Airborne • %02d'%stage
    data=bpy.data.curves.new(name,'CURVE');data.dimensions='3D';data.bevel_depth=.011;data.bevel_resolution=0
    for i in range(142):
        pos=(rng.uniform(-17,17),rng.uniform(-10,12),rng.uniform(-3,13))
        s=data.splines.new('POLY');s.points.add(1)
        s.points[0].co=(*pos,1);s.points[1].co=(pos[0]+.014,pos[1],pos[2]+rng.uniform(.014,.068),1)
    o=put(name,data,grp,(x,0,0));mat,p=pbr(name,(1,.28,.06),0,.4);p.inputs['Emission Color'].default_value=(1,.18,.022,1) if stage==7 else (.61,.7,1,1)
    p.inputs['Emission Strength'].default_value=3;data.materials.append(mat)
    keys(o,'location',[(beg,(x,0,-1)),(end,(x+1,0,2))],fps)

