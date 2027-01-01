"""Outer banks of Pelagia. A fully explorable metre-grid bathymetric mesh
surrounds the more finely sampled lagoon. Split boundary triangles share
vertices with the 1/3 m tiles, eliminating cracks at every map transition.
"""
from land import Field,smooth,map_coordinates,gaussian_filter
from meshlib import *
from scipy.interpolate import RegularGridInterpolator
R=832
SIZE=2*R+1
MAX=718.
STEP=64
stations={
    'J':(-389,-376,75), # large rorquals
    'K':(26,-489,62),    # feeding dolphins
    'L':(523,161,46),    # open jelly basin
    'M':(-482,176,49),   # turtle bank
    'N':(-506,-108,53),  # limestone reef
    'O':(233,489,46),    # whalefall
    'P':(442,-402,92),   # cold current
    'Q':(436,-89,57),    # fish cleaning station
    'R':(-243,472,49)}   # marine lab
dest=BASE/'build'/'high_seas.npz'
class Offshore:
    def __init__(self):
        p=np.load(dest)
        self.h=p['height'];self.n=p['normal'];self.mask=p['mask']
    def sample(self,x,z,field):
        ix=np.clip(np.asarray(x)+R,0,2*R-.001); iz=np.clip(np.asarray(z)+R,0,2*R-.001)
        a=ix.astype('i4');b=iz.astype('i4');u=ix-a;v=iz-b
        if field.ndim>2:u=u[...,None];v=v[...,None]
        return (field[b,a]*(1-u)+field[b,a+1]*u)*(1-v)+(field[b+1,a]*(1-u)+field[b+1,a+1]*u)*v
    def floor(self,x,z):return self.sample(x,z,self.h)
def basin(core):
    rng=np.random.default_rng(409713)
    z,x=np.mgrid[-R:R+1,-R:R+1].astype('f4')
    def ridge(scale,amp=1.):
        n=math.ceil(2*R/scale+7)
        return amp*map_coordinates(rng.standard_normal((n,n)).astype('f4'),[x/scale+n/2,z/scale+n/2],order=3,mode='reflect')
    broad=ridge(152);mid=ridge(61);roll=ridge(18);rough=ridge(5);pits=ridge(1.57)
    bed=-113.+27.*broad+13.*mid+3.*roll+1.01*rough+.32*pits
    boundary=np.maximum(np.abs(x),np.abs(z))
    # Southern fault, transverse volcanic chain and sediment ripples
    bed-=56.*np.exp(-((x-.48*z-14.+mid*24)/104.)**2)*smooth(161,375,z)
    bed+=61.*np.exp(-((z+144.-.25*x+mid*20)/61.)**2)
    bed=np.clip(bed,-229.,-24.)
    def shelf(px,pz,sx,sz,level,slope=1.):
        nonlocal bed
        d=np.hypot((x-px)/sx,(z-pz)/sz)
        t=smooth(1.85,.59,d+(mid*.13+roll*.035)*smooth(.52,.89,d))
        bed+=(level+(4.*roll+1.11*rough+.34*pits+4.*mid)*slope-bed)*t
    for px,pz,rx,rz,y,slope in [
        (-389,-376,162,120,-128.,2.1),(26,-489,134,112,-74.,1.83),(523,161,102,119,-31.,1.4),
        (-482,176,143,123,-12.,.92),(-506,-108,125,92,-16.,1.7),(233,489,125,100,-194.,1.73),
        (442,-402,170,122,-129.,2.51),(436,-89,110,91,-12.4,.82),(-243,472,102,121,-31.,1.31),
        (-627,466,111,144,-36.,1.),(31,337,89,129,-41.,1.32),(639,-161,62,111,-44.,1.9),
        (593,492,96,127,-71.,2.8),(-601,-568,77,99,-62.,1.93),(307,89,72,97,-41.,1.6)
        ]:shelf(px,pz,rx,rz,y,slope)
    def local(key,rx,rz,level,bump=1.):
        nonlocal bed
        px,pz,_=stations[key]
        d=np.hypot((x-px)/rx,(z-pz)/rz)
        weight=smooth(1.5,.51,d)
        bed+=weight*(level+(roll*1.21+rough*.58+pits*.18)*bump-bed)
    local("M",50,57,-8.,1.07)
    local("Q",54,55,-9.56,.94)
    local("N",38,44,-17.45,1.25)
    local("R",49,43,-22.,.79)
    local("R",35,33,-21.5,.14)
    local("O",36,33,-189.,.186)
    local("L",51,44,-64.,2.51)
    # channel through a coral garden and wave-eroded limestone ridge
    for key,offsets in {
        'Q':[(-10,0,8,25,4.7),(7,-3,7,22,4.4),(-2,-15,12,8,3.),(6,14,5,8,3.4),(-22,21,6,15,4.7),(20,5,9,7,4.3)],
        'M':[(-21,-1,14,18,3.76),(15,-11,13,8,3.4),(-3,26,12,5,1.83),(22,18,13,7,3.87)],
        'N':[(-14,7,8,26,9.1),(12,7,9,25,8.4),(-8,-17,8,9,8.8),(5,-29,8,18,8.8),(1,-8,9,23,-4.)],
        'K':[(-38,6,22,19,42.),(27,6,29,17,26.),(12,-53,21,38,37.)],
        'L':[(21,-6,9,21,17.),(-24,5,13,11,22.),(-6,-27,6,7,18.)]
    }.items():
        px,pz,_=stations[key]
        for u,v,w,h,amp in offsets:bed+=amp*np.exp(-((x-px-u)/w)**2-((z-pz-v)/h)**2)
    bed=np.where(bed>-3.3,-3.3+1.8*np.tanh((bed+3.3)/1.8),bed)
    bed=np.maximum(-237.,bed)
    # A rounded moat connects inner terrain exactly high- and low-resolution.
    near_h=core.h[::3,::3]
    fringe=near_h[np.clip(z.astype('i4')+256,0,512),np.clip(x.astype('i4')+256,0,512)]
    base=gaussian_filter(fringe,4.3)
    base=fringe+(base-fringe)*smooth(256.,271.,boundary)
    w=smooth(256.,343.,boundary)
    h=base+(bed-base)*w+(rough+roll*3.4)*4*w*(1.-w)
    h=np.clip(h,-241.,-1.3).astype('f4')
    dy,dx=np.gradient(h)
    nn=unit(np.stack([-dx,np.ones_like(h),-dy],axis=-1))
    prom=h-gaussian_filter(h,2.45)
    ao=np.clip(.87+.43*prom,.26,1.)
    reef=np.maximum(smooth(.32,1.1,np.hypot(dx,dy)),smooth(-.4,.9,.63*rough+.36*roll+.21*pits))
    for k in "MOR":
        px,pz,_=stations[k]
        reef*=1.-.88*np.exp(-((x-px)/21.)**2-((z-pz)/19.)**2)
    mask=np.stack([reef,ao,smooth(-1.,1.,rough*.59+mid*.43),smooth(-.75,.75,mid*.5+pits*.13)],axis=-1)
    mask=mask.astype('f4')
    midbox=slice(R-256,R+257)
    mask[midbox,midbox]=core.mask[::3,::3]
    nn[midbox,midbox]=core.n[::3,::3]
    return h,nn,mask
def split_seam(idx,v,n,c,edge,core):
    along=0 if abs(edge)==1 else 2
    fixed=2-along
    inner=np.abs(v[:,fixed]-256*np.sign(edge))<.00001
    hit=np.flatnonzero(inner[idx].sum(1)==2)
    output=idx[inner[idx].sum(1)!=2]
    assert len(hit)==STEP
    more=[];newx=[];newz=[]
    for i in hit:
        a,b,d=idx[i]
        if not inner[a]:a,b,d=b,d,a
        elif not inner[b]:a,b,d=d,a,b
        k=len(v)+len(newx)
        more.extend([[a,k,d],[k,k+1,d],[k+1,b,d]])
        for ratio in [1/3,2/3]:
            p=v[a]*(1.-ratio)+v[b]*ratio
            newx.append(p[0]);newz.append(p[2])
    x,z=np.array(newx),np.array(newz)
    append_v=np.stack([x,core.floor(x,z),z],axis=-1)
    return np.vstack([output,more]),np.vstack([v,append_v]),np.vstack([n,core.sample(x,z,core.n)]),np.vstack([c,core.sample(x,z,core.mask)])
def tiles(core,h,n,mask):
    idx=grid(STEP,STEP,True)
    count=0
    for z0 in range(-R,R,STEP):
        for x0 in range(-R,R,STEP):
            inside_x=-256<=x0<256; inside_z=-256<=z0<256
            if inside_x and inside_z:continue
            a=np.s_[R+z0:R+z0+STEP+1,R+x0:R+x0+STEP+1]
            z,x=np.mgrid[z0:z0+STEP+1,x0:x0+STEP+1]
            v=np.column_stack([x.ravel(),h[a].ravel(),z.ravel()])
            normals=n[a].reshape(-1,3); colors=mask[a].reshape(-1,4)
            edge=0
            if inside_x and z0 in (-320,256):edge=1 if z0==256 else -1
            if inside_z and x0 in (-320,256):edge=2 if x0==256 else -2
            t=idx
            if edge:t,v,normals,colors=split_seam(t,v,normals,colors,edge,core)
            mesh('off_%02d_%02d'%((x0+R)//STEP,(z0+R)//STEP),v,t,normals,col=colors,make_lod=False)
            count+=1
    print(count,'outer tiles')
if __name__=='__main__':
    core=Field()
    h,n,mask=basin(core)
    np.savez(dest,height=h,normal=n,mask=mask)
    (ASSETS/'ocean/offshore.pdat').write_bytes(h.tobytes())
    print('High seas depths',-h.max(),-h.min())
    for code,(x,z,r) in stations.items():print(code,x,z,h[R+z,R+x])
    tiles(core,h,n,mask)

