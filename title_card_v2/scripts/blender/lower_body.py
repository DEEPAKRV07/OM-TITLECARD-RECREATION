"""Tapered, articulated trouser lofts and welted shoes behind partial portrait projections."""
from environment import *
fractions={'hand':.47,'suit':.558,'front':.56,'calm':.484,'shade':.455}
def finish(grp,ob,h,k):
    # top fraction, local hip center/outer radius at the shirt, ankle, knee and foot angle.
    shapes={
        'hand':(.47,[(.431,.159,.27,.356,-.31),(.691,.166,.773,.708,.25)]),
        'shade':(.455,[(.349,.177,.158,.296,-.32),(.707,.174,.81,.763,.29)]),
        'calm':(.484,[(.367,.179,.203,.339,-.25),(.65,.167,.827,.698,.15)]),
        'suit':(.558,[(.325,.182,.313,.295,-.32),(.695,.216,.948,.834,.32)]),
        'front':(.56,[(.406,.181,.493,.467,-.16),(.695,.178,.763,.741,.17)])}
    if k not in shapes:return
    f,legs=shapes[k];height=h*f;w=height*{'hand':.766,'suit':.485,'front':.537,'shade':.62,'calm':.59}[k]
    cloth,_=pbr('Graphite suiting '+k,(.047,.051,.067),.24,.5)
    boot,_=pbr('Polished leather '+k,(.023,.024,.029),.48,.32)
    def part(n,pts,nx,ny,mat,role,uv=None):
        o=mesh(k+' / '+n,grp,tuple(ob.location),pts,grid(nx,ny),mat,uv)
        o.rotation_euler=ob.rotation_euler.copy();o['kind']=role;o['texture']='assets/cutouts/tower.png' if role=='fabric' else '';o['power']=1
        o['reprise']=ob['reprise'];o['slot']=k;o.data.polygons.foreach_set('use_smooth',np.ones(len(o.data.polygons),bool))
    for side,(hip,r,ankle,knee,yaw) in enumerate(legs):
        n=40;rows=78;v=[];uv=[]
        # Flow a sample of the hero's trouser folds down each loft, mapped to its own knee.
        right=side^(k in ('calm','suit'))
        model=np.array([(390,95,206),(435,108,189),(490,117,170),(530,109,155),(555,104,151),(612,104,151),(688,104,157),(724,111,157)] if not right else [(407,228,271),(441,204,287),(483,243,313),(513,258,311),(544,251,297),(585,241,279),(650,210,251),(680,205,237)])
        
        for j in range(rows):
            d=j/(rows-1)
            cut=f*(.82 if k!='hand' else .842)
            t=.952-d*(.952-cut)
            half=.698 if k!='suit' else .701
            width=w*r*np.interp(t,[cut,cut+.045,.672,.692,.72,.756,.84,.89,.92,.944,.952],[1.02,1.015,.753,.694,.735,.637,.59,.55,.61,.65,.57])
            xc=w*(np.interp(t,[cut,half,.952],[hip,knee,ankle])-.5)
            bend=(.019 if k in ('suit','shade') else -.012)*math.sin(math.pi*d)
            xc+=h*bend*(1 if side else -.37)
            row=np.interp(t,[cut,half,.952],[model[0,0],model[3,0],model[-1,0]])
            u0,u1=[np.interp(row,model[:,0],model[:,ix]) for ix in (1,2)]
            z=h*(f*.5-t)
            yc=h*(np.interp(t,[cut,half,.952],[.087,.022,.028])+(.01 if side==0 else -.01))
            for i in range(n+1):
                a=i*2*math.pi/n
                mix=(1+math.cos(a)*(.97 if side else -.97))*.5
                uv.append(((u0+(u1-u0)*mix)/330,1-row/800))
                crease=math.cos(a*3+t*11)*.029+math.cos(a*7-t*6)*.024+.017*math.sin(a*9+t*42)
                fold=(math.sin(t*175+2.8*math.sin(a+1.91))*.095+math.cos(t*231-3*math.sin(a))*.037)*(.16+.84*math.exp(-((t-.716)/.058)**2)+.7*math.exp(-((t-.924)/.03)**2))
                rad=width*(1+crease+fold)
                v.append((xc+rad*math.cos(a),yc+rad*math.sin(a)*1.12,z+h*.0026*math.sin(a*2+t*71)))
        part('Trousers '+str(side),v,n+1,rows,cloth,'fabric',uv)
        for sole in (0,1):
            verts=[];rows=24
            for j in range(rows):
                s=j/(rows-1);y=h*(.076-.159*s)
                rise=h*np.interp(s,[0,.12,.24,.38,.60,.78,.95,1],[.034,.071,.083,.071,.037,.033,.027,.015])
                radius=h*np.interp(s,[0,.08,.45,.7,.88,.97,1],[.001,.03,.035,.041,.038,.023,.0004])
                for i in range(n+1):
                    a=i*2*math.pi/n;x=radius*math.cos(a)
                    z=(.007+.007*math.sin(a))*h if sole else .009*h+rise*(math.sin(a)*.5+.5)
                    verts.append((w*(ankle-.5)+x*math.cos(yaw)-y*math.sin(yaw),x*math.sin(yaw)+y*math.cos(yaw),h*(f*.5-1)+z))
            part(('Sole 'if sole else 'Upper ')+str(side),verts,n+1,rows,boot,'boot')

