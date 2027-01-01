"""Macrocystis-inspired columnar kelp with air bladders, corrugated blades,
holdfast roots and swept-back surface fronds. LODs share the same spines."""
from sculpt import *
import garden as bed
from scipy.ndimage import gaussian_filter
def colored(h,phase,tip=0,stipe=.0):
    h=np.asarray(h)
    return np.stack([np.clip(.51+.33*h+.16*tip,.1,1),.12+stipe+h*0.,np.clip(h,.0,1.),h*0.+phase],axis=-1)
HEIGHT=14.
def kelp(i,lod):
    random.seed(991+61*i)
    m=Form()
    angles=np.linspace(0,TAU,3 if i<2 else 2,endpoint=False)+i
    for j,a in enumerate(angles):
        reach=1. if j==0 else rr(.63,.98)
        base=.95+rr(.01,.34)
        lean=rr(.37,1.3)
        k=rr(0,6.28)
        pull=A([np.cos(a),0,np.sin(a)])
        side=A([-np.sin(a),0,np.cos(a)])
        def spine(t):
            t=A(t)
            rise=(t*reach*HEIGHT-.19)*(1.-.072*t**9)
            xp=lean*t+base*t**.59+.17*np.sin(t*11+k)*t**.45
            zp=.21*t*np.cos(t*10.+k)+.12*np.sin(t*6.6+k)*t**.44
            return xp[...,None]*pull+zp[...,None]*side+rise[...,None]*Y+X*((t**5)*1.55)[...,None]
        intervals=[36,24,15,10][lod]
        sides=[7,5,4,3][lod]
        h=np.linspace(.0,1.,intervals)
        c=colored(np.repeat(h,sides+1),.43,stipe=.88)
        m.tube(spine(h),.048*(1.-.61*h),c,sides)
        for b in range(7):
            direction=unit(A([rr(-1,1),0.,rr(-1,1)]))
            r=rr(.177,.49)
            if lod<2:
                t=A([.0,.29,.67,1.])
                branch=direction*r*t[:,None]+spine(.038)*np.power(1.-t[:,None],.83)
                branch[:,1]-=.078*t
                m.tube(branch,[.039,.034,.027,.016],[.63,1.,0.,.42],4)
        count=round((35+i*2)*reach)
        for n in range(count):
            h=.089+.91*(n+rr(-.25,.25))/count
            th=a+.51+(1. if n%2 else -1.)*1.36+.62*np.sin(h*10.76+1.7*k)+rr(-.38,.38)
            p=spine(h)
            direction=A([np.cos(th),0,np.sin(th)])
            width_dir=A([-np.sin(th),0,np.cos(th)])
            vein=rr(0,.996)
            length=rr(.68,1.97)*(.88+.19*h)
            width=rr(.058,.144)
            pitch=rr(.057,.54)
            wav=rr(.53,1.71)
            theta=rr(-1.29,1.29)
            sag=rr(-.92,.17)
            bend=rr(.18,.43)
            if lod==3 and n%2 and h<.7:continue
            nseg=[19,12,7,4][lod]
            across=[4,2,2,1][lod]
            uv=uv_grid(nseg+1,across+1)
            v=uv[...,1];u=uv[...,0]*2-1
            phi=theta*.41+v*theta*1.26+np.sin(v*7.7+wav*3.5)*.37
            edge=(np.maximum(.0,np.sin(v**.8*pi))**.64)*(.82+.18*np.sin(31.*v+wav*4.8))
            w=width*(.076+.94*edge)
            if lod==3:w*=1.48
            p0=p+direction*.092+Y*.014
            ax=v*length*.86
            up=v*length*(pitch+sag*v)+.15*np.sin(v*6.28)*length
            z=v*length*bend*np.sin(wav*v*4.+theta)
            curl=(np.sin(25.*v+u*1.96+theta*3.)*.29*u*u+.32*u*u)*w
            v0=p0+direction*ax[...,None]+Y*up[...,None]+width_dir*z[...,None]
            v0+=(width_dir*np.cos(phi)[...,None]+Y*np.sin(phi)[...,None])*(u*w)[...,None]
            v0+=(Y*np.cos(phi)[...,None]-width_dir*np.sin(phi)[...,None])*curl[...,None]
            meta=colored(v0[...,1]/HEIGHT,vein,v)
            m.surface(v0,meta,st=uv)
            if lod<2:
                ortho=np.column_stack([width_dir,Y,-direction])
                m.ellipsoid(p+direction*.057,[.046,.046,.091],[.84,.92,h*reach,vein],8 if not lod else 5,5 if not lod else 3,ortho)
    m.finish(('lod%d_'%lod if lod else '')+'c_kelp%d'%i,False)
def populate():
    random.seed(68635)
    f=bed.F
    ceil=np.fromfile(ASSETS/'ocean/swim.pdat','f4').reshape(f.h.shape)
    colors='91632b a2772f 84662e b08930 776432 8c722c 90672b a28435 976431 947433 6d7132'.split()
    plants=[]
    def place(x,z,s,reach):
        hi=f.sample(x,z,ceil)
        ground=f.floor(x,z)
        h=ground-.116
        if hi>ground+1.82 or h>-4.9:return
        y=(-h-.37)*reach
        if y<2.45:return
        if np.hypot((x+121),(z-41.))<2.99:return
        sz=rr(.82,1.24)*s
        col=rgb(pick(colors))**2.03*rr(.81,1.27)
        p=[x,h,z]
        ang=rr(-pi,pi)
        bed.put('c_kelp'+str(random.randrange(4)),p,[sz,y/HEIGHT,sz],ang,bed.UP,col,9+rr(.015,.95),3)
        plants.append(p)
    for x,z in [(-124.55,37.5),(-117.85,37.13),(-125.05,34.5),(-116.38,33.76),(-125.1,30.2),(-118.24,30.1),(-125.42,24.),(-116.99,23.12),(-123.11,43.9)]:
        place(x,z,1.18,.98)
    for j in range(780):
        a=rr(.0,TAU)
        r=rr(.08,1.)**.59
        x,z=-121+np.cos(a)*35*r,35+np.sin(a)*40*r
        gap=abs(x+121+1.31*np.sin(z*.23))<2.7 and 18<z<48.
        if gap or abs(z-27.)<4 and abs(x+109)<7.4:continue
        if any(abs(p[0]-x)+abs(p[2]-z)<1.73 for p in plants):continue
        dense=.55*np.sin(x*.37+z*.164)+.57*np.cos(x*.25-z*.296)
        if rr(.0,1.)>dense*.56+.81:continue
        scale=rr(.51,1.19)
        height=rr(.71,1.087) if rr(.0,1.)>.21 else rr(.23,.61)
        place(x,z,scale,height)
    bed.write("kelp")
if __name__=='__main__':
    for i in range(4):
        for j in range(4):kelp(i,j)
    populate()

