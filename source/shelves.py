"""Distribute the reefs on offshore sea mounts. Keep a sand path through
each dense habitat. Colliders and the navigation raster use the same points."""
from offshore import *
from scipy.ndimage import maximum_filter
import garden as bed
import random
rng=np.random.default_rng(72833)
rr=random.uniform
choose=random.choice
random.seed(123379)
def populate(F):
    bed.F=F
    RANGES={'N':76,'M':85,'Q':85,'R':52,'K':44,'O':48,'L':71}
    def scatter(n,depth=False):
        extra=[]
        for k,radius in RANGES.items():
            x,z,unused=stations[k]
            m=int(n*.087 if k in 'NMQ' else n*.027)
            dx,dz=rng.uniform(-1.,1.,(2,m))*radius
            extra.append(np.stack([dx+x,dz+z]))
        xx,zz=np.hstack([rng.uniform(-746,746,(2,n//2))]+extra)
        good=np.maximum(abs(xx),abs(zz))>256.
        x,z=xx[good],zz[good]
        y=F.floor(x,z);norm=F.sample(x,z,F.n);mix=F.sample(x,z,F.mask)
        factor=np.full_like(x,.35)
        for key,radius in RANGES.items():
            px,pz,_=stations[key]
            factor=np.maximum(factor,smooth(radius*1.4,radius*.32,np.hypot(x-px,z-pz)))
        for key,size in [('O',19.),('R',24.),('N',7.),('M',4.),('Q',2.75)]:
            px,pz,_=stations[key]
            if key in 'MNQ':
                d=np.hypot((x-px),.51*(z-pz-6.))
            else:d=np.hypot((x-px),z-pz)
            factor*=smooth(size-1.,size+2.,d)
        if depth:factor*=smooth(-48,-12,y)
        return x,y,z,norm,mix,factor
    x,y,z,n,mask,w=scatter(156000)
    chance=(.19+mask[:,0]*.45)*w*(.53+.47*smooth(-122,-39,y))
    for j in np.flatnonzero(rng.random(len(x))<chance):
        h=y[j]
        q=rr(.37,2.43)
        if rr(.0,1.)<.31:q=rr(2.86,6.69)
        if h<-37 and rr(0,1)<.24:q*=1.43
        q=min(q,-h*1.15)
        if mask[j,0]<.37:q*=.51
        variant=choose(['coast_land_rocks_02','boulder_01','coast_rocks_05']+[None]*5) if q>2.3 else None
        decor=round(q*rr(.45,1.51)) if -42.<h<-3.1 and q>1.66 else 0
        bed.stone([x[j],y[j],z[j]],q,v=variant,up=unit(n[j]*.7+bed.UP),decor=decor)
    # Connected vaulted swim-throughs, not just negative-space holes.
    for x,z,s,r in [(-506,-108,23.,.12),(-505,-117,20.9,-.32),(-506,-124,19.,.23),(-520,-88,15.,.91),(-490,-106,17.,-.64),(-475,141,8.6,.74),(445,-116,12.,.39)]:
        bed.arch(x,z,s,r)
    # Living areas and nursery meadows
    x,y,z,n,mask,w=scatter(385000,True)
    chance=w*(.023+.659*mask[:,0])*(.62+.38*mask[:,1])
    for j in np.flatnonzero(rng.random(len(x))<chance):
        k=choose([0]*14+[1,1,1,2,2,2,3,3,4,4,4,5,7,8])
        sz=rr(.19,1.1)
        if k==1:sz*=1.66
        if k in (0,2,3) and rr(.0,1.)<.13:sz*=1.76
        sz=min(sz,-y[j]*.51)
        up=unit(n[j]+np.array(bed.UP)*.51)
        col=None
        if k==0 and rr(.0,1.)<.61:
            col=bed.palettes[0][min(len(bed.palettes[0])-1,int(mask[j,3]*len(bed.palettes[0])))]
        bed.colony([x[j],y[j],z[j]],sz,k,up,col=col)
    for x0,z0,area,clumps in [(-482.,176.,49,23850),(436.,-89.,33.,2860),(-506.,-108.,51.,2186)]:
        phase=rng.uniform(.0,TAU,clumps);d=rng.random(clumps)**.643*area
        x=x0+d*np.cos(phase);z=z0+d*np.sin(phase)
        y=F.floor(x,z);n=F.sample(x,z,F.n)
        want=np.sin(x*.48+z*.23)*.5+np.sin(z*.81-x*.395)*.32+np.cos(x*1.47+z*.52)*.25
        for j in np.flatnonzero((want>.033)&(y>-18.)&(y<-1.55)):
            sz=rr(.39,1.37)*(.94+.28*want[j])
            bed.colony([x[j],y[j],z[j]],sz,6,unit(n[j]+bed.UP))
    # An additional garden of broad sea fans at the gateway on the inner map
    core=Field()
    for x,z,sz,col in [(63.,-.95,4.3,'ef4823'),(69.,-1.6,4.62,'ed671b'),(70.2,-3.6,3.95,'e8ae35'),(61.1,-3.,3.54,'f78228'),(67.9,-1.72,2.6,'ad1936'),(64.3,-1.5,2.8,'912347'),(69.31,-4.19,3.27,'f0552f')]:
        y=core.floor(x,z)
        p=np.array([x,y,z])
        bed.colony(p,sz,1,bed.UP,rr(-.54,.41),col)
        for j in range(8):
            xx=x+rr(-.95,.95);zz=z+rr(-.68,.63)
            bed.colony([xx,core.floor(xx,zz),zz],rr(.66,1.68),choose([0,2,3,4,5]))
    bed.write('banks')
def clearance(F):
    result=F.h.copy()
    bounds={}
    for (cx,cz,k,tier),data in bed.groups.items():
        if k.startswith(('c_grass','r_arch','r_coast_land')):continue
        if k not in bounds:
            b=bed.rock_vertices(k)[0]
            bounds[k]=(b.max(0),b.min(0))
        hi,lo=bounds[k]
        a=np.asarray(data)
        x,y,z=a[:,3],a[:,7],a[:,11]
        size=np.linalg.norm(a[:,[0,4,8]],axis=1)
        rad=max((hi[0]-lo[0]),(hi[2]-lo[2]))*.39*size
        top=y+hi[1]*a[:,5]
        ix,iz=np.rint(x+R).astype('i4'),np.rint(z+R).astype('i4')
        np.maximum.at(result,(iz,ix),top)
        for idx in np.flatnonzero(rad>.85):
            span=int(np.ceil(rad[idx]))
            yy,xx=np.mgrid[-span:span+1,-span:span+1]
            w=(xx*xx+yy*yy)/(rad[idx]*rad[idx])
            region=result[iz[idx]-span:iz[idx]+span+1,ix[idx]-span:ix[idx]+span+1]
            np.maximum(region,np.where(w<1.,top[idx]-.43*w*span,-500.),out=region)
    clear=np.maximum(result,gaussian_filter(maximum_filter(result,size=2),.57))
    (ASSETS/'ocean/clearance.pdat').write_bytes(np.minimum(-.5,clear).astype('f4').tobytes())
    print('Outer bank clearance',clear.shape)
if __name__=='__main__':
    TAU=math.tau
    F=Offshore()
    populate(F)
    clearance(F)

