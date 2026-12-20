"""Bespoke shoes on the shoulder sculpture. Build volume and leather charts in boot coordinates."""
import numpy as np
def boot_field(S,X,Y,D):
    # Heel, quarter, instep, vamp and toe. Use the same last for the pair.
    idx=np.where(Y[:,0]>592)[0]
    xx=X[idx,:,None];yy=Y[idx,:,None]
    field=np.full_like(S[idx],-300.)
    for x,z in ((101,1),(181,-22)):
        t=D[None,None,:]-z
        u=xx-x
        d=674-yy
        width=np.interp(t,[-30,-26,-19,0,17,41,58,69,78,81],[3,12,17,19,17,20.2,20,17,9,1]).astype('f')
        sole=1.+np.square(np.maximum(t-57,0)/12)+2.6*np.exp(-((t-14)/9)**2)
        roof=np.interp(t,[-30,-20,0,13,25,38,48,64,77,81],[16,35,47,47,41,34,28,25,19,10]).astype('f')
        low=np.maximum(-30.-t,t-81.)
        outline=np.minimum((width-np.abs(u)),-low)
        outsole=np.minimum(outline+.75,np.minimum(d-sole,sole+7.5-d))
        leather=(1-((np.abs(u)/width)**2.75+(np.abs(d-roof*.45)/(roof*.55))**2.2)**.4)*18.
        leather=np.minimum(np.minimum(leather,d-sole-3),-low)
        ankle=18.5-np.sqrt(u*u+((t+.5)*.91)**2+np.maximum(0,42.-d)**2)
        upper=np.maximum(leather,ankle)+np.maximum(0,9-np.abs(leather-ankle))**2/36
        for j in range(5):
            b=18+j*5.65
            upper+=1.3*np.exp(-((t-b)/1.52)**2)*np.exp(-(u/12)**6)*np.exp(-((d-42+.64*(b-22))/6)**2)
        field=np.maximum(field,np.maximum(outsole,upper))
    w=np.clip((yy-602)/26,0,1)
    S[idx]=S[idx]*(1-w)+field*w
def unwrap(uv,v,tex):
    # A continuous unwrap along the wearer's toe axis, with the chart seam beneath the sole.
    u=uv[:,0];t=(1-uv[:,1])*680
    x=u*264
    z=-v[:,1]*680
    d=674-t
    r=x>140
    run=z-np.where(r,-22,1)
    dx=x-np.where(r,181,101)
    floor=d-14.-np.clip((40.-run)*.17,0,9)
    arc=.5+np.arctan2(dx,floor)/(2*np.pi)
    floorRows=tex.shape[0]-int(tex.shape[0]*.925)
    rows=tex.shape[0]-floorRows
    h,w=tex.shape;w//=2
    a,b=np.mgrid[:floorRows,:w].astype('f')
    along=b/w*130-40;around=np.abs(a/floorRows-.5)
    grain=np.random.default_rng(735).normal(size=a.shape)
    def peak(s,r):return np.exp(-np.square(s/r))
    value=26+40*peak(around-.08,.107)+5*grain
    value+=57*peak(around-.13,.038)*peak(along-55,31)+34*peak(around-.06,.049)*peak(along-68,9)
    quarter=around-.16-.062*np.tanh((along-15)/8)
    value+=24*peak(quarter,.012)-19*peak(quarter+.013,.013)
    value-=18*peak(along-51-56*around**2,.91)
    value+=16*peak(along-53-56*around**2,.74)
    for i in range(5):
        b=18+i*5.65
        l=along-b-22*around*(-1 if i%2 else 1)
        value+=(-36*peak(l-1.1,1.9)+51*peak(l,1.05))*np.exp(-(around/.091)**6)
        value+=82*peak(around-.092,.014)*peak(along-b,1.54)
    value=np.where(around>.302,17+grain*2+24*peak(around-.345,.011),value)
    value+=41*peak(around-.30,.008)+23*(np.sin(along*2)>0)*peak(around-.284,.009)
    value=np.uint8(np.clip(value,6,200))
    tex[rows:,:w]=tex[rows:,w:]=value
    use=t>=624
    uv[use,0]=np.clip((run[use]+40)/130,.02,.98)
    uv[use,1]=(1.-np.clip(arc[use],.015,.985))*floorRows/h
    return tex
