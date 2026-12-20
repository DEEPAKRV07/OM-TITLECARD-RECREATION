"""Orthographic inspection of the same geometry used by the movie. Slide lighting, textured or clay."""
from common import *
import moderngl as gl
import numpy as np,trimesh,math
from PIL import Image,ImageDraw,ImageFont
class Studio:
    def __init__(self,size=(396,780)):
        c=self.c=gl.create_standalone_context(require=330)
        self.size=size
        self.out=c.simple_framebuffer(size);self.out.use()
        self.pr=c.program(vertex_shader="""#version 330
        in vec3 xyz,normal;in vec2 st;
        out vec3 n,p;out vec2 uv;
        uniform float aspect,ang,scale,cen;
        void main(){
            vec3 v=xyz-vec3(0.,0.,.5);
            float s=sin(ang),c=cos(ang);
            mat3 r=mat3(c,s,0.,-s,c,0.,0.,0.,1.);
            p=r*v;n=r*normal;uv=vec2(st.x,1.-st.y);
            gl_Position=vec4((p.x-cen)*aspect*1.887*scale,p.z*1.887*scale,p.y,1.);
        }""",fragment_shader="""#version 330
        uniform sampler2D plate;uniform float color;in vec3 n,p;in vec2 uv;out vec4 frag;
        void main(){
            vec3 N=normalize(n);
            vec3 view=vec3(0.,-1.,0.);
            vec3 L=normalize(vec3(-.39,-.55,.72));
            vec3 R=normalize(vec3(.59,.41,.67));
            float d=max(0.,dot(N,L));
            float rim=max(0.,dot(N,R));
            float f=pow(clamp(1.-abs(N.y),0.,1.),3.);
            vec3 a=vec3(.88,.915,1.)*(.239+.52*d+.27*rim+.09*f);
            a+=pow(max(0.,dot(N,normalize(L+view))),18.)*.1;
            float t=texture(plate,uv).g;
            vec3 b=vec3(.87,.93,1.)*(t*(.8+d*.26)+.046+.22*rim+.067*f);
            float head=1.-smoothstep(.143,.228,uv.y);
            b=mix(b,vec3(.969,.981,1.)*(1.025*t+.012+.034*rim+.027*f),head*.97);
            frag=vec4(mix(a,b,color),1.);
        }""")
        self.pr['aspect']=size[1]/size[0]
        c.enable(gl.DEPTH_TEST)
    def bind(self,tag):
        c=self.c
        d=np.load('assets/meshes/'+tag+'.npz')
        v,tri,uv,rev=[d[k]for k in ['positions','indices','uv','back']]
        self.v=v
        n=trimesh.Trimesh(v,tri,process=False).vertex_normals
        a=np.column_stack((v,n,uv)).astype('f');a[:,6]*=.5
        b=a.copy();b[:,6]+=.5
        self.va=c.vertex_array(self.pr,[(c.buffer(np.vstack((a,b)).tobytes()),'3f 3f 2f','xyz','normal','st')],index_buffer=c.buffer(np.int32(tri+rev[:,None]*len(a)).tobytes()))
        im=Image.open('assets/meshes/'+tag+'.png')
        self.tex=c.texture(im.size,1,im.tobytes());self.tex.swizzle='RRR1';self.tex.build_mipmaps()
        self.tex.use(0)
    def pic(self,angle,color=True):
        a=math.radians(angle)
        x=self.v[:,0]*math.cos(a)-self.v[:,1]*math.sin(a)
        self.pr['cen']=(float(x.max())+float(x.min()))/2
        self.pr['scale']=min(1.,self.size[0]/self.size[1]/np.ptp(x))
        self.pr['ang']=a;self.pr['color']=float(color)
        self.out.clear(.118,.132,.163,1.);self.va.render()
        return Image.frombytes('RGB',self.size,self.out.read()).transpose(Image.Transpose.FLIP_TOP_BOTTOM)
def views(tag):
    w,h=332,643;studio=Studio((w*2,h*2));studio.bind(tag)
    canvas=Image.new('RGB',(5*w,h+36),(13,16,20))
    dr=ImageDraw.Draw(canvas)
    for i,(angle,color) in enumerate([(0,True),(0,False),(45,False),(90,False),(154,False)]):
        pic=studio.pic(angle,color)
        canvas.paste(pic.resize((w,h),Image.Resampling.LANCZOS),(i*w,0))
        dr.text((i*w+16,h+8),tag.upper()+'   /   '+('SILVER' if color else 'CLAY')+'   '+str(angle)+' deg',fill='#e0e4f1',font=ImageFont.load_default(size=15))
    canvas.save('analysis/'+tag+'_sculpt.jpg',quality=95)
if __name__=='__main__':
    for slot in sys.argv[1:]:views(slot)

