"""Geometry utilities shared by the wreck, vents, kelp and mobile animals."""
from meshlib import *
import random
from scipy.interpolate import PchipInterpolator
from scipy.spatial.transform import Rotation
X,Y,Z=np.identity(3)
pi=np.pi
TAU=2*np.pi
A=np.asarray
rr=random.uniform
pick=random.choice
def rot(angle,axis=Y):return Rotation.from_rotvec(axis*angle).as_matrix()
def lerp(a,b,t):return (1.-t)*a+t*b
def uv_grid(rows,cols):
    u,v=np.meshgrid(np.linspace(0.,1.,cols),np.linspace(0.,1.,rows))
    return np.stack([u,v],axis=-1)
def orient(n):
    n=unit(n)
    h=Y if np.abs(n[1])<.93 else X
    u=unit(np.cross(h,n))
    v=np.cross(n,u)
    return u,v,n
def style(i=0,shade=1.,var=None,extra=0.):
    return A([i/32.,shade,rr(.3,.77) if var==None else var,extra])
class Form:
    def __init__(self):
        self.count=0;self.nodes=[];self.tris=[];self.norms=[];self.st=[];self.tags=[];self.weights=[]
        self.boxes=[]
    def add(self,v,f,tag,st=None,n=None,w=None):
        def field(q,channels,default=.0):
            if q is None:q=default
            a=np.asarray(q)
            if a.size==channels or a.ndim==0:return np.broadcast_to(a,(len(v),channels))
            return a.reshape(len(v),channels)
        v=np.array(v,dtype='f4').reshape(-1,3); f=np.array(f,dtype='i4').reshape(-1,3)
        if n is None:n=normal(v,f)
        self.nodes.append(v);self.tris.append(f+self.count);self.norms.append(field(n,3))
        self.count+=len(v)
        self.st.append(field(st,2));self.tags.append(field(tag,4,1.));self.weights.append(field(w,2))
    def surface(self,v,tag,flip=False,st=None,n=None,w=None,close=False):
        rows,cols,dim=v.shape
        if st is None:st=uv_grid(rows,cols)
        f=grid(cols-1,rows-1,flip)
        if close and n is None:
            n=normal(v.reshape(-1,3),f).reshape(rows,cols,3)
            n[:,0]=n[:,-1]=unit(n[:,0]+n[:,-1])
        self.add(v,f,tag,st,n,w)
    def block(self,c,size,tag,basis=None,solid=False):
        c=A(c);size=A(size)*.5
        if basis is None:basis=np.eye(3)
        if solid:self.boxes.append([*c,*size])
        # Separate seams for each face of manufactured objects.
        pos=[];norm=[];faces=[];st=[]
        for axis in range(3):
            i=(axis+1)%3;j=(axis+2)%3
            for d in [1,-1]:
                k=len(pos)
                faces.extend([[k,k+1,k+2],[k+2,k+3,k]])
                nm=basis[:,axis]*d
                for a,b in [(-1,-1),(1,-1),(1,1),(-1,1)]:
                    pos.append(c+nm*size[axis]+basis[:,i]*(a*d*size[i])+basis[:,j]*(b*size[j]))
                    norm.append(nm)
                    st.append([a*size[i],b*size[j]])
        self.add(pos,faces,tag,st,norm)
    def ellipsoid(self,c,r,tag,seg=10,rings=6,basis=None,w=None):
        v,f,st=sphere(seg,rings)
        n=unit(v/r)
        v=v*r
        if basis is not None:
            n=n@basis.T
            v=v@basis.T
        self.add(v+c,f,tag,st,n,w)
    def tube(self,pts,rad,tag,seg=8,cap=False,scale=1.,w=None):
        pts=A(pts)
        tangent=unit(np.gradient(pts,axis=0))
        g=orient(tangent[0])[0]
        side=unit(np.cross(tangent,g))
        if np.min(np.linalg.norm(side,axis=1))<.3:
            g=unit(A([.881,.92,-.37]));side=unit(np.cross(tangent,g))
        across=unit(np.cross(side,tangent))
        angles=np.linspace(0.,TAU,seg+1)[None,:,None]
        ring=across[:,None,:]*np.cos(angles)+side[:,None,:]*np.sin(angles)*scale
        dist=np.broadcast_to(rad,(len(pts),))
        v=pts[:,None,:]+ring*dist[:,None,None]
        self.surface(v,tag,close=True,w=w)
        if cap:
            for ix,di in [(0,-1),(-1,1)]:
                f=[[0,j,j+1] for j in range(1,seg-1)]
                if di<0:f=[t[::-1] for t in f]
                cc=A(tag)
                if cc.ndim>1:cc=cc.reshape(len(pts),seg+1,4)[ix,:seg]
                self.add(v[ix,:seg],f,cc,n=tangent[ix]*di,w=w)
    def rod(self,a,b,r,tag,seg=8,cap=True,w=None):
        self.tube([a,b],r,tag,seg,cap,w=w)
    def torus(self,c,n,r,rad,tag,segments=24,seg=6,stretch=1.):
        a,b,_=orient(A(n))
        angular=np.linspace(0.,TAU,segments+1)
        ring=a*np.cos(angular[:,None])*stretch+b*np.sin(angular[:,None])
        t=np.linspace(0.,TAU,seg+1)
        nx=unit(ring)[:,None,:]*np.cos(t)[None,:,None]+n*np.sin(t)[None,:,None]
        v=A(c)+ring[:,None,:]*r+nx*rad
        self.surface(v,tag,True,n=nx)
    def finish(self,name,lod=True,weighted=False):
        v,f,n,st,col,w=[np.concatenate(seq) for seq in [self.nodes,self.tris,self.norms,self.st,self.tags,self.weights]]
        print(name,len(v),'v',len(f),'f')
        return mesh(name,v,f,n,st,col,w if weighted else None,lod)

