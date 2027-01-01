"""Plant the benthic landscape; group static colonies by streaming cell.
Colours are linear, transforms are Godot's three packed rows plus custom data."""
from meshlib import *
from land import Field,smooth
from collections import defaultdict,Counter
from math import sin,cos,pi,sqrt,hypot,floor
import random
import functools
F=Field()
random.seed(893271)
rng=np.random.default_rng(8809)
rand=random.random; roll=random.uniform; choice=random.choice
TAU=pi*2
groups=defaultdict(list)
avoid=[]
stats=Counter()
origins=[(0,0,35),(-66,-31,26),(66,-5,29),(-47,65,27),(-122,35,34),(-18,-115,38),(103,-91,29),(111,108,34)]
UP=(0.,1.,0.)

@functools.cache
def tint(col):
    return np.maximum(0.,rgb(col))**2.08
def basis(up,angle):
    nx,ny,nz=up
    l=sqrt(max(nz*nz+ny*ny,.00001))
    a=np.array([[l,nx,0],[-nx*ny/l,ny,-nz/l],[-nx*nz/l,nz,ny/l]])
    c=cos(angle);s=sin(angle)
    return a@np.array([[c,0,s],[0,1,0],[-s,0,c]])
def put(model,pos,sz,angle=0.,up=UP,color=None,klass=0.,tier=1,mat=None):
    x,y,z=pos
    if mat is None:mat=basis(up,angle)
    mat=mat*np.asarray(sz)
    cx,cz=floor(x/14),floor(z/14)
    if color is None:color=[.5,.5,.5]
    custom=[*color,klass]
    groups[cx,cz,model,tier].append([*mat[0],x,*mat[1],y,*mat[2],z,*custom])
    stats[model.split('_')[0]]+=1
    return mat

@functools.cache
def rock_vertices(name):
    data=(STAGE/(name+'.pm')).read_bytes()
    n=struct.unpack_from('<I',data)[0]
    return (np.frombuffer(data,dtype='f4',count=n*3,offset=16).reshape(-1,3),np.frombuffer(data,dtype='f4',count=n*3,offset=16+12*n).reshape(-1,3))

palettes=[
    'c88543 eaa16f c17762 d48167 8d715f 946455 c9ac77 d4a963 b49668 7cab97 3d9487 8ab9b4 405a94 85aede ab80a3 997ac3 7e80b8 db9889',
    'fa532e de3920 f17729 d74020 b23228 f6ae65 f16437 cb3364 a63154 9f547c e58664 d43d26',
    'c86931 bd4633 f08851 bca167 828e44 9ba353 73a7a1 68aa91 d4c4a2 ac6063 cd7049',
    'c45028 ff7c16 e0a12c ea9b48 9e452d b03923 b28361 d25855 692e47 954988 624177 8358b4',
    '79934f 9eaf4b 428870 b79459 8f9655 528269 726545 75bc8a d49970',
    'bf624f dc7446 c3667b b792cf cb73b3 67b281 47886a 95a85d 5d8781 7fb47c',
    '588640 69914c 799744 588f49 80a351 4f782f 39634c 488455 6e934b 879c49 53804b',
    '221d4c 222136 353072 2e173d 331846 5a182c 47214d',
    'f24921 ec4526 e4844e d63226 eb8741 456098 2764ad de461c',
    '8c7d34 6f793e 838841 756f3c 94834c a49c4f 88733b 647b47',
    'ff8947 c4534a df927e d887ad b195db ab6ea0 eed58e',
]
palettes=[s.split() for s in palettes]
variants=[
    '007 007 015 015 015 120 120 053 053 061 061 061 061 035 035 121 010 067 047 044 027 040 020 095 107 058 034 013 076 002 005 086 024 022 105 037'.split(),
    ['fan0','fan1'],['plate0','plate1','plate2'],['sponge0','sponge1','sponge2'],['brain0','brain1'],
    ['anem0','anem1'],['grass0','grass1','grass0','grass2'],['urchin'],['star'],['kelp0','kelp1','kelp2'],['soft0','soft1']]
def colony(p,s,k=0,up=UP,angle=None,col=None,v=None,seed=None,tier=None):
    if angle is None:angle=rand()*TAU
    if seed is None:seed=roll(.02,.97)
    if not v:v=choice(variants[k])
    if not col:col=choice(palettes[k])
    scale=s*np.array([roll(.84,1.16),roll(.78,1.20),roll(.84,1.19)])
    if k==0 and v in ('037','086','005','095','020','002'):scale[1]*=.70
    if k==1:scale[2]*=.86
    if k==4:scale[1]*=roll(.77,1.32)
    if tier is None:
        span=s*[1.,1.,.88,.68,1.,.57,.4,.41,.38,2.,.73][k]
        tier=0 if span<.54 else (1 if span<1.1 else (2 if span<2.4 else 3))
    offset=s*[.127,.024,.057,.038,.134,.035,.038,.0,.0,.045,.063][k]
    pos=np.asarray(p)-np.asarray(up)*offset
    if pos[1]>-.68:return
    return put('c_'+v,pos,scale,angle,up,tint(col)*roll(.82,1.15),k+seed,tier)

def stone(p,scale,v=None,angle=None,up=UP,tier=None,decor=0,hard=True):
    if v is None:v='crag'+str(random.randrange(8))
    if angle is None:angle=rand()*TAU
    if tier is None:tier=3 if scale>3.3 else (2 if scale>1.35 else (1 if scale>.56 else 0))
    sz=np.array([roll(.87,1.1),roll(.67,1.13),roll(.86,1.15)])*scale
    if v=='boulder_01':sz[1]*=.93
    anchor=np.array(p,dtype='f4')
    crag=v.startswith('crag')
    anchor+=np.array(up)*scale*(.042 if crag else -.144)
    m=put('r_'+v,anchor,sz,angle,up,tier=tier)
    if (hard and scale>=1.55) or decor:
        vertices,norms=rock_vertices('r_'+v)
        dims=(vertices.max(0)-vertices.min(0))*sz
        if hard and scale>=1.55:
            center=anchor+m@((vertices.max(0)+vertices.min(0))*.5)
            avoid.append([*center,*(.43*dims),angle])
        if decor:
            picks=rng.integers(0,len(vertices),size=decor*5+4)
            normal=unit(norms[picks]@m.T)
            for idx,n in zip(picks,normal):
                if n[1]<.28:continue
                pos=anchor+m@vertices[idx]
                if pos[1]>-1 or pos[1]<-43:continue
                k=choice([0,0,0,0,0,0,2,2,4,4,3,3,5,7,1])
                s=min(roll(.14,.29)*scale,1.36)
                if k==1:s*=1.4
                colony(pos,s,k,unit(n+.75*np.array(UP)))
                decor-=1
                if decor<=0:break

def arch(px,pz,size,angle):
    y=float(F.floor(px,pz))-.5
    center=np.array([px,y,pz])
    mat=put('r_arch',center,[size,size*1.09,size*.94],angle,tier=3)
    for a in np.linspace(-.16,pi+.16,14):
        q=center+mat@np.array([cos(a)*.388,sin(a)*.40,.026*cos(4*a)])
        avoid.append([*q,size*.124,size*.123,size*.129,angle])
    v,n=rock_vertices('r_arch')
    nn=n@mat.T
    for idx in rng.choice(len(v),int(size*16)):
        if nn[idx,1]<.02:continue
        pos=center+mat@v[idx]
        if pos[1]<-.95 and pos[1]>F.floor(pos[0],pos[2])-.3:
            k=choice([0,0,0,0,0,1,2,4,3,3,5,6])
            colony(pos,roll(.27,1.35)*(1.4 if k==1 else 1.),k,unit(unit(nn[idx])+.34*np.array(UP)))
    for sign in [-1,1]:
        for j in range(6):
            q=center+mat@np.array([sign*roll(.34,.53),roll(-.07,.14),roll(-.116,.18)])
            q[1]=max(q[1]-.6,float(F.floor(q[0],q[2]))-.1)
            stone(q,size*roll(.18,.36),decor=3)

def candidates(n):
    # Stratify placement by water temperature and macro-relief.
    x,z=rng.uniform(-206.,206.,size=(2,n))
    reef,ao,mix,pattern=F.sample(x,z,F.mask).T
    y=F.floor(x,z); normals=F.sample(x,z,F.n)
    focus=np.zeros(n)
    for px,pz,r in origins:
        focus=np.maximum(focus,smooth(1.7,.61,np.hypot(x-px,z-pz)/r))
    vacancy=((x+47)/5.7)**2+((z-65)/17.4)**2
    exposure=.24+.76*focus
    exposure*=smooth(.8,1.55,vacancy)
    return x,y,z,normals,reef,ao,mix,pattern,exposure
def populate():
    x,y,z,n,r,ao,mix,pattern,w=candidates(65000)
    live=(y>-64.)*smooth(-102,-68,x)
    wanted=w*(.08+r*.65)*(.6+ao*.32)
    ids=np.flatnonzero(rng.random(len(x))<wanted)
    for i in ids:
        a=r[i];s=roll(.21,1.1)
        if rand()<.56:s=roll(.98,3.36)
        if rand()<.145:s=roll(3.7,6.65)
        if a<.33:s*=.63
        if y[i]>-3.05:s*=.65
        if hypot(x[i],z[i]-7)<3.35:continue
        v=choice(['boulder_01','boulder_01','coast_rocks_05','coast_land_rocks_02',None,None,None,None,None,None,None,None]) if s>2. else None
        up=unit(n[i]*.72+np.array(UP))
        dec=0 if live[i]<.46 or s<1.62 else int(roll(.72,1.72)*s)
        stone([x[i],y[i],z[i]],s,v=v,up=up,decor=dec)
    x,y,z,n,r,ao,mix,pattern,w=candidates(331000)
    live=smooth(-60,-18,y)*smooth(-126,-70,x)
    wanted=w*live*(.026+.815*r**1.14)*(.6+ao*.41)
    for i in np.flatnonzero(rng.random(len(x))<wanted):
        if y[i]>-1.7:continue
        s=roll(.22,1.05)
        if rand()<.18:s*=1.76
        if rand()<.025:s*=1.9
        if y[i]>-3.5:s*=.69
        k=choice([0]*16+[1,2,2,2,2,3,3,4,4,4,4,5,7,8])
        if k==1:s*=1.62
        if k in (7,8):s=roll(.49,1.26)
        if k==5:s*=1.25
        up=unit(n[i]+np.array(UP)*(.12 if k in (4,7,8) else .81))
        # Slight neighbourhood affinity makes larger patches read as one colony.
        col=None
        if k==0 and rand()<.39:
            col=palettes[k][min(int(pattern[i]*len(palettes[k])),len(palettes[k])-1)]
        colony((x[i],y[i],z[i]),s,k,up,col=col)
    x,y,z,n,r,ao,mix,pattern,w=candidates(155000)
    grass=smooth(-28,-12,y)*(.47+.48*smooth(77,109,-x))
    wanted=grass*w*(.036+smooth(.42,.79,mix)*.83)*(.35+.56*r)
    for i in np.flatnonzero(rng.random(len(x))<wanted):
        radius=roll(.26,1.22)
        k=choice(variants[6]);pal=choice(palettes[6])
        for j in range(random.randint(4,15)):
            dx=roll(-radius,radius);dz=roll(-radius,radius)
            xx=x[i]+dx;zz=z[i]+dz
            iy=int((zz+256)*3);ix=int((xx+256)*3)
            h=F.h[iy,ix]
            normal=F.n[iy,ix]
            if normal[1]<.59:continue
            point=[ix/3.-256,h,iy/3.-256]
            colony(point,roll(.58,1.31)*radius,6,normal,col=pal,v=k)
    # Few individual sponges and echinoderms below the photic zone.
    x,y,z,n,r,ao,mix,pattern,w=candidates(20500)
    for i in np.flatnonzero((y<-22)&(rng.random(len(x))<(.3+.55*r)*w)):
        k=choice([1,3,3,7,8])
        colony([x[i],y[i],z[i]],roll(.6,1.8),k,unit(n[i]+np.array(UP)*.59))
def focal():
    arch(-5.9,-13.4,10.4,-.18)
    arch(65.6,-7.7,17.6,.21)
    arch(-70.,-45.,9.5,-.55)
    arch(-109.,27.,14.,.27)
    # Plateaus, anemone gardens and a pass through the first reef.
    for x,z,s,v in [
        (-4.34,4.65,4.32,'crag4'),(-3.02,4.42,2.55,'crag1'),(-4.82,2.39,3.32,'coast_rocks_05'),
        (-6.21,-.25,5.3,'crag7'),(-4.96,.73,4.22,'boulder_01'),(-5.6,-5.8,2.0,'crag6'),
        (3.75,4.74,2.1,'crag6'),(4.35,3.62,2.76,'coast_rocks_05'),(3.23,2.28,2.91,'crag4'),
        (4.3,.35,3.32,'crag0'),(5.9,-3.37,5.2,'crag1'),(7.55,-4.95,6.,'crag7'),
        (-2.2,-6.6,1.8,'crag3'),(-8.4,-14.0,5.6,'crag0'),(-3.0,-13.,4.1,'crag5'),
        (9.,-11.,4.9,'crag7'),(8.2,-13.,3.9,'crag2'),(-15.,-6.,4.86,'crag4')]:
        stone([x,F.floor(x,z),z],s,v,decor=int(s*3.8))
    for x,z,s,k,model,angle,col in [
        (3.36,4.19,2.8,1,'fan1',-.51,'ed5438'),
        (3.88,4.66,1.66,0,'015',-.2,'efba67'),(3.13,3.32,2.,0,'120',1.4,'7a9ae5'),
        (3.16,4.78,1.68,3,'sponge2',1.2,'c4522f'),(2.49,4.38,1.61,2,'plate0',2.4,'cd6324'),
        (-3.34,4.28,2.2,0,'007',-.22,'e2b690'),(-3.99,3.22,2.5,1,'fan0',.31,'e84a26'),
        (-4.85,3.4,2.15,0,'120',-.2,'789cac'),(-4.84,1.04,2.4,3,'sponge0',.7,'c2754c'),
        (-4.22,1.64,1.9,3,'sponge1',1.65,'e69221'),(-4.15,2.7,1.9,2,'plate2',1.4,'8eaf67'),
        (-6.1,-1.6,2.9,1,'fan1',.13,'b43828'),(-5.26,-1.86,2.15,0,'061',.0,'815b95'),
        (-3.2,2.85,2.05,5,'anem0',.4,'b680b9'),(-2.18,3.82,1.33,4,'brain0',1.,'6aaf85'),
        (5.,-3.,2.67,0,'015',1.85,'eaa966'),(6.,-4.21,3.15,1,'fan0',-.25,'d64432'),
        (-4.7,-12.,2.65,1,'fan1',-.46,'e58a33'),(4.,-4.54,2.1,2,'plate1',.13,'d57737')]:
        colony((x,float(F.floor(x,z)),z),s,k,angle=angle,col=col,v=model)
    for x,z in [(-11,-2.),(-3.,2.),(4.38,2.8),(5,-4),(-2.85,-8.3),(-6,-3),(-4,4.1),(-5.,7.),(3.,5.)]:
        for j in range(61):
            xx=x+roll(-2,2);zz=z+roll(-2,2)
            if abs(xx)<1.35:continue
            h=F.floor(xx,zz)
            norm=F.sample(xx,zz,F.n)
            k=choice([0,0,0,0,0,2,2,2,3,4,5,6,6,6,6,6,7])
            colony((xx,h,zz),roll(.38,1.12),k,unit(norm+.51*np.array(UP)))

def write(path):
    names=sorted({k[2] for k in groups})
    with (ASSETS/'ocean'/(path+'.pdat')).open('wb') as f:
        f.write(struct.pack('<I',len(names)))
        for name in names:
            key=name.encode('utf8')
            f.write(struct.pack('<I',len(key))+key)
        f.write(struct.pack('<I',len(groups)))
        for (cx,cz,k,tier),data in sorted(groups.items()):
            buf=np.array(data,dtype='<f4')
            assert np.isfinite(buf).all()
            f.write(struct.pack('<iiiiI',cx,cz,names.index(k),tier,len(data)))
            f.write(buf.tobytes())
        f.write(struct.pack('<I',len(avoid)))
        f.write(np.array(avoid,dtype='<f4').tobytes())
    print('World',path, 'groups',len(groups),'instances',dict(stats),'physics',len(avoid))
if __name__=='__main__':
    populate();focal();write('colonies')

