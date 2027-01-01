"""Branching sea fans, foliose corals, sponge barrels and wind-bent marine plants.
All shapes grow in three dimensions. Normalised local coordinates are in metres."""
from meshlib import *
from scipy.spatial import Voronoi
from scipy.ndimage import map_coordinates,gaussian_filter
from scipy.interpolate import CubicSpline
from scipy.spatial.transform import Rotation
from numpy import sin,cos,pi,sqrt
import random
tau=2*pi
rng=np.random.default_rng(6409)
def roll(a=0.,b=1.):return rng.uniform(a,b)
def line(a,b,s):
    return a+(b-a)*s
def concat(*args):
    return np.stack(np.broadcast_arrays(*args),axis=-1)
def length(x):
    return np.linalg.norm(x,axis=-1)
def rotate(q,a):
    return q@Rotation.from_euler('y',a).as_matrix().T
def cross_frame(tangent):
    # Parallel-transport frame avoids spinning a stripe around the skeleton.
    sides=[]
    base=np.array([0,0,1]) if abs(tangent[0,-1])<.85 else np.array([0,1,0])
    for t in tangent:
        base=unit(np.cross(t,np.cross(base,t)))
        sides.append(base)
    ax=np.array(sides)
    return ax,np.cross(tangent,ax)

class Growth:
    def __init__(self):
        self.parts=[];self.index=0
    def patch(self,v,col=None,n=None,uv=None,flip=False):
        h,w=v.shape[:2]
        t=grid(w-1,h-1,flip)
        if n is None:
            b,a=np.gradient(v,axis=(0,1))
            n=unit(np.cross(a,b))
            if flip:n=-n
        if uv is None:
            b,a=np.mgrid[0:h,0:w]
            uv=concat(a/(w-1),b/(h-1))
        if col is None:col=np.ones((h,w,4),dtype='f4')
        self.add(v,t,n,uv,col)
    def add(self,v,t,n,uv,col):
        count=v.size//3
        vc=v.reshape(-1,3)
        cc=np.broadcast_to(col,(*v.shape[:-1],4)).reshape(-1,4)
        self.parts.append((vc,t+self.index,n.reshape(-1,3),uv.reshape(-1,2),cc))
        self.index+=count
    def tube(self,spine,radius,sides=6,cc=None,squash=1.0):
        spine=np.asarray(spine,dtype='f4')
        count=len(spine)
        dirs=unit(np.gradient(spine,axis=0))
        ax,ay=cross_frame(dirs)
        theta=np.linspace(0,tau,sides+1)
        c=cos(theta)[None,:,None];s=sin(theta)[None,:,None]
        dv=c*ax[:,None,:]+s*ay[:,None,:]*squash
        radii=np.broadcast_to(radius,count)
        v=spine[:,None,:]+radii[:,None,None]*dv
        tilt=np.gradient(radii)/np.maximum(.0001,length(np.gradient(spine,axis=0)))
        n=unit(dv-tilt[:,None,None]*dirs[:,None,:])
        if cc is not None:cc=np.broadcast_to(cc,(count,4))[:,None,:]
        self.patch(v,cc,n)
    def ellipsoid(self,pos,axes,color,seg=10,rings=6,mat=None):
        a,t,uv=sphere(seg,rings)
        v=a*np.asarray(axes)
        n=unit(a/np.asarray(axes))
        if mat is not None:v=v@mat.T;n=n@mat.T
        self.add(v+np.asarray(pos),t,n,uv,np.asarray(color))
    def finish(self,name,lod=True):
        v,t,n,uv,c=[np.concatenate(ar) for ar in zip(*self.parts)]
        ok=np.isfinite(n).all(axis=1)&(np.linalg.norm(n,axis=1)>.2)
        n[~ok]=[0,1,0]
        print(name,len(t),'faces',np.round(np.ptp(v,0),3))
        return mesh(name,v,t,n,uv,col=np.clip(c,0,1),make_lod=lod)

def fan(i):
    b=Growth()
    w=roll(.48,.65)
    h=roll(.58,.81)
    # A thicket of gorgonin branches supports a small polygonal lattice.
    def warp(p):
        u=p[...,0]; y=p[...,1]
        z=.043*sin(u*10+y*4)*sin(y*4)+.024*cos(13*y+u*7.)+.013*sin(29*u+y*11.)
        return concat(u,y,z)
    def interior(p):
        x=p[...,0];y=p[...,1]
        a=np.arctan2(y-h*.56,x)
        d=np.hypot(x/w,(y-h*.56)/(h*.50))
        rad=.97+.066*sin(4*a+2.7)+.046*sin(12*a)+.06*cos(19*a)
        return (d<rad)&(y>.106+np.abs(x)*.56)&(y>0)
    q=rng.random((1470,2))*[w*2,h*1.22]-[w,0]
    poly=Voronoi(q)
    lines=np.array([x for x in poly.ridge_vertices if len(x)==2 and min(x)>=0])
    pts=poly.vertices[lines]
    use=interior(pts.mean(1))&(length(pts[:,1]-pts[:,0])<.065)
    en=warp(pts[use])
    for start,end in en:
        delta=unit(end-start)
        h0=start[1]/h;h1=end[1]/h
        r=roll(.00225,.0044)*(1.08-.3*h0)
        b.tube([start-r*delta*.65,end+r*delta*.65],r,4,[[.84,.66,h0,.4],[.89,.6,h1,.4]])
    def branch(a,angle,dist,r,depth):
        s=np.linspace(0,1,6)
        end=a+np.array([sin(angle),cos(angle)])*dist
        path=a[None,:]+(end-a)[None,:]*s[:,None]
        path[:,0]+=sin(pi*s)*roll(-.018,.018)
        p=warp(path)
        x=p[:,1]/h
        b.tube(p,line(r,r*.49,s),6,concat(.73+.18*x,.55+.14*s,x,.3))
        if depth>0:
            for j in [-1,1]:
                tilt=np.clip(angle+roll(.28,.70)*j,-1.24,1.24)
                target=end+np.array([sin(tilt),cos(tilt)])*dist*.68
                if depth>=3 or interior(target):
                    branch(end,tilt,dist*roll(.64,.87),r*.66,depth-1)
    b.tube([[0,-.06,.02],[.015,.035,.02],[.0,.15,.012]],[.041,.027,.012],9,[.65,.61,.04,.6])
    for tilt in [-1.04,-.69,-.27,.11,.60,1.03]:
        branch(np.array([.007,.08]),tilt,roll(.145,.21),roll(.0105,.016),4)
    b.finish('c_fan%d'%i)
def plate(i):
    b=Growth()
    # Each successive cup grows out of the shared centre; lower plates are older.
    for j in range(10+i*3):
        a=j*2.399+roll(-.2,.2); lvl=j/(10+i*3)
        phi=roll(0,tau)
        count=62;n=10
        r,t=np.mgrid[.002:1:complex(n),0:tau:complex(count+1)]
        dx=np.cos(t);dz=np.sin(t)
        R=r*roll(.18,.31)*(1.-.45*lvl)*(1+.126*sin(3*t+phi)+.06*sin(7*t-phi)+.034*sin(15*t+phi)+.018*sin(t*25))
        y=r**1.7*(.065+.023*sin(5*t-phi)+.012*sin(12*t+phi)+.007*cos(27*t+phi))
        v=concat(dx*R+.15*(1.-lvl),y+R*dx*(.34+lvl*.7),dz*R*.84)
        v=rotate(v,a)+[0,.058+lvl*.236,0]
        c=concat(.72+.23*r+.05*lvl,.36+.42*r**10,r*.82+.13*lvl,sin(t*13)*.2+.5)
        b.patch(v,c)
    b.tube([[0,-.08,0],[0,.09,0],[0,.28,0]],[.13,.14,.043],16,[.44,.39,.16,.36])
    b.finish('c_plate%d'%i)
def sponge(i):
    b=Growth()
    for k in range(1 if i==0 else 7):
        az=k*2.4
        size=roll(.7,1.15) if i>0 else 1
        height=roll(.26,.58)*size if i else .62
        w=.073*size if i else .24
        slope=roll(.25,.57) if k>0 else .065
        # Lips fold inward, continuing down to a dark, closed hollow.
        ry=[-.05,.13,.26,.42,.61,.79,.91,.97,1,.985,.90,.77,.61,.42,.27,.17,.17]
        rw=[.60,.83,1.02,1.13,1.13,1,.89,.87,.855,.765,.73,.83,.86,.80,.56,.21,.002]
        if i==1:rw=[.62,.76,.81,.82,.86,.89,.94,.97,1.,.94,.78,.73,.72,.66,.53,.32,.0]
        a=np.linspace(0,tau,53)
        m=np.arange(len(rw))[:,None]
        t=a[None,:];y=np.array(ry)[:,None]
        fn=.08*sin(5*t+az+y*2)+.052*sin(t*12-y*2+az)+.027*sin(t*24+az)+.033*sin(t*31+y*11)
        R=np.array(rw)[:,None]*w*(1.+fn+(.04+.06*sin(t*4))*sin(t*17+az))
        yy=y*height+y**3*(.02*sin(4*t+az)+.014*sin(t*8+az))
        v=concat(cos(t)*R+height*y*slope+(.133 if k else 0),yy,R*sin(t)+y*y*.065)
        v=rotate(v,az)
        c=concat(np.where(m<9,.48+.4*y,y**4*.80),.44+fn, y*.75+.22*np.exp(-.7*(m-8)**2),.55+.20*sin(t*24))
        b.patch(v,c,flip=True)
    b.finish('c_sponge%d'%i)
def anemone(i):
    b=Growth()
    count=206
    for k in range(count):
        a=k*2.399
        r=sqrt((k+.1)/count)
        q=roll(0,tau)
        h=roll(.12,.19)+.06*(1.-r)
        t=np.linspace(0,1,8)
        tx=r*(.20+.065*t)+sin(5*t+q)*.008*t
        v=rotate(concat(tx,t*h-.075*r**2+.05,.014*sin(4*t+q)*t),a)
        v[:,0]+=.034*t*t
        w=roll(.006,.010)
        radius=w*np.array([1.21,1,1,.92,.91,1.28,1.31,.11] if i==0 else [1.5,1.14,1,.95,.86,.75,.47,.08])
        b.tube(v,radius,5,concat(.27+.66*t,.39+.45*t,t,roll(.25,.9)))
    b.ellipsoid([0,.003,0],[.204,.054,.204],[.43,.41,.25,.5],28,12)
    b.finish('c_anem%d'%i)
def grass(i):
    b=Growth()
    # Strap leaves with a raised midrib, variable torsion and bent tips.
    count=[39,29,18][i]
    for k in range(count):
        a=roll(0,tau)
        x=roll(.01,.21)
        h=roll(.16,.57)*(1.14-x*2.1)
        w=roll(.007,.018) if i<2 else roll(.021,.041)
        s,u=np.mgrid[0:1:8j,-1:1:3j]
        bend=roll(.09,.26)
        width=w*np.maximum(0.,1.-s**(4+i))**.4*(.79+.21*cos(s*8))
        direction=roll(-1.5,1.5)*s
        v=concat(x+bend*s*s+.005*(1.-abs(u))+width*u*sin(direction),s*h-.045*s*s-.04,width*u*cos(direction))
        if i==2:v[:,:,0]+=.025*sin(s*10)
        v=rotate(v,a)
        b.patch(v,concat(.27+.7*s,.44+.32*(1.-abs(u)),s,roll(.25,1.)))
    b.finish('c_grass%d'%i)
def coral_mound(i):
    a,t,uv=sphere(90,46)
    x,y,z=a.T
    rad=.5+.024*sin(x*7.+i)*cos(y*5.+i)+.018*sin(z*9.+i)*cos(y*4.2)+.009*sin(x*22-z*7.)*sin(z*19)
    v=a*rad[:,None]*[1.,.64,.83]+[0,.117,0]
    c=concat(.68+.26*y,.6,.5+y*.5,.5)
    mesh('c_brain%d'%i,v,t,n=unit(a/[1,.64,.83]),uv=uv,col=c)
def urchin():
    b=Growth()
    b.ellipsoid([0,.067,0],[.091,.075,.091],[.41,.61,.23,.45],24,13)
    for i in range(180):
        a=i*2.4;y=roll(-.35,1.)
        d=np.array([sin(a)*sqrt(1-y*y),y,cos(a)*sqrt(1-y*y)])
        x0=np.array([0,.068,0])
        b.tube([x0+.058*d,x0+d*roll(.125,.24)],[.0037,.0005],4,[[.44,.5,.16,.38],[.9,.8,.91,.68]])
    b.finish('c_urchin')
def starfish():
    b=Growth()
    for i in range(5):
        t=np.linspace(0,1,17)
        p=concat(t*.175,.018+.015*cos(t*pi)+.006*sin(t*8),.015*sin(5*t+i))
        b.tube(rotate(p,tau*i/5),.037*(1.05-.77*t-.16*t**6),10,concat(.71+t*.16,.58,.32+.27*t,.58),squash=.62)
    b.ellipsoid([0,.031,0],[.051,.029,.051],[.88,.58,.52,.65],24,12)
    b.finish('c_star')
def arc():
    # Karst arch with irregular cross-section, undercut ceiling and flared feet.
    a,t=np.mgrid[-.36:3.50:176j,0:tau:65j]
    R=.124+.026*cos(2*a)-.018*sin(3*a)+.011*sin(13*a+2*t)+.009*sin(21*a+5*t)
    R+=.008*sin(23*t+39*a)+.008*sin(5*t-11*a)+.006*cos(14*t+7*a)
    v=concat((.39+R*cos(t))*cos(a),(.40+R*cos(t))*sin(a),R*sin(t)*1.08+.026*cos(4*a))
    n=unit(np.cross(*np.gradient(v,axis=(0,1))))
    q=.41+.050*sin(12*a-3*t)+.045*sin(9*a+10*t)+.013*sin(23*a+19*t)
    c=concat(q*1.03,q,q*.87,.84+.14*cos(t*1.7))
    b=Growth();b.patch(v,c,n=n,flip=True);b.finish('r_arch')
if __name__=='__main__':
    for i in range(3):grass(i);sponge(i);plate(i)
    for i in range(2):fan(i);anemone(i);coral_mound(i)
    urchin();starfish();arc()

