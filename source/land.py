"""Bathymetry of the fictional Pelagia survey area, metres, north = -Z.
The same height field drives the flight computer, animal navigation and seabed."""
from meshlib import *
from scipy.ndimage import map_coordinates,gaussian_filter
R=256
PPM=3
N=R*2*PPM+1
TILE=32
seed=771985

def smooth(a,b,x):
    f=np.clip((x-a)/(b-a),0,1)
    return f*f*(3-2*f)
def synth():
    rng=np.random.default_rng(seed)
    z,x=np.mgrid[-R:R:complex(N),-R:R:complex(N)].astype('f4')
    def noise(scale,amplitude=1):
        h=int(2*R/scale+7)
        return map_coordinates(rng.standard_normal((h,h)).astype('f4'),[z/scale+h/2,x/scale+h/2],order=3,mode='reflect')*amplitude
    def g(x0,z0,rx,rz,theta=0):
        a,b=np.cos(theta),np.sin(theta)
        dx,dz=x-x0,z-z0
        return np.exp(-(((dx*a+dz*b)/rx)**2+((dz*a-dx*b)/rz)**2))
    def flats(h,tx,tz,sx,sz,level,strength=1):
        return h+(level-h)*strength*smooth(1,.47,np.hypot((x-tx)/sx,(z-tz)/sz))

    n0=noise(45);n1=noise(21);n2=noise(9);n3=noise(3.2);n4=noise(1.5);n5=noise(.73);n6=noise(.375)
    # A weathered shelf breaks off into the blue-water pass to the north.
    outer=smooth(44,105, -z+7*n1+10*np.sin(x*.061)+8*n0)
    temperate=smooth(78,123,-x+n1*6)
    cove=g(-66,-31,38,40)
    near=np.hypot(x,z)
    h=-11.5 + n0*1.8 + n1*1.5 + n2*1.65 + n3*.35 + cove*4.8 -temperate*5.4
    h+= -10*smooth(22,100,z+8*n1+8*n0)-outer*(35+6*n0+2*n2)
    h+= -14*smooth(75,168,x+9*n1)
    h+= -21*smooth(149,225,np.maximum(np.abs(x),np.abs(z))+5*n1)
    # The abyss is a double-walled flooded caldera with a winding floor.
    trench=np.hypot((x-111+.12*(z-105))*.90,z-108)
    cut=trench+n1*4.8+n2*2.8+n3*.65
    h-=smooth(91,52,cut)*37+smooth(51,31,cut)*64+smooth(31,15,cut)*18
    h+=17*g(85,57,10,28,-.47)+12*g(143,142,9,28,-.5)
    h=flats(h,111,108,15,17,-145,.8)
    # A seamount, a north-south canyon, and a group of shallow knolls.
    for px,pz,rx,rz,angle,a in [
      (0,-119,17,26,.3,28),(-34,-105,12,21,.5,24),(-67,-129,19,14,.7,22),
      (89,-92,11,52,.32,36),(120,-86,8,40,.28,39),(142,-112,12,28,.28,22),
      (68,-7,13,24,.1,-8),(52,-18,10,27,.18,10),(82,0,9,21,-.38,10),
      (-137,24,7,39,.24,10),(-108,48,8,27,-.4,11),(-149,44,13,11,-.43,7),
      (-65,58,11,27,-.25,12),(-25,61,9,21,-.6,9),(-49,87,19,8,-.2,11),
      (-104,-78,11,31,.6,11),(-8,114,18,44,-.75,8),(-26,30,13,11,.3,6),
      (38,28,8,34,.2,8),(30,-58,10,23,-.7,7),(12,-30,6,18,-.12,6),
      (-30,-24,13,6,.75,5),(-78,-6,16,5,.25,4),(-47,-45,4,18,.22,5)
    ]:
        h+=a*g(px,pz,rx,rz,angle)
    # Entry lagoon, framed by two raised coral shoulders and a sand channel.
    local=-8.65+n2*.55+n3*.22+.62*np.sin(z*.21+.2)
    for px,pz,rx,rz,angle,a in [
       (-6.8,1,3.9,8.9,.21,3.15),(6.9,-2,4.2,14,-.12,3.83),
       (4.2,6,1.8,2.8,.78,1.5),(-3.45,4,1.8,2.3,.4,1.55),
       (-11,-14,5,9,-.28,2.6),(-1.5,-13,3.1,6,.24,2.78),
       (13,-20,6,7,-.55,3.05),(-18,7,4.8,14,-.5,3.16),(-3,17,9,3,.1,2.85),
       (17,10,4,8,.7,2.7),(-4,-22,8,4,.4,-1.65),
    ]:local+=a*g(px,pz,rx,rz,angle)
    channel=np.exp(-((x-1.35*np.sin(z*.35)) / 2.4)**2)
    local-=channel*.52
    h=h+(local-h)*smooth(35,16,near)
    h=flats(h,-47,65,19,27,-23.5,.99)
    h=flats(h,-66,-31,17,21,-6.1,.86)
    h=flats(h,66,-5,7,11,-16.8,.85)
    h=flats(h,-18,-115,12,16,-47,.65)

    reef=smooth(-.55,1.0,n3*.67+n2*.75+n1*.26+n4*.34+np.sin(x*.43+z*.3)*.16+.08)
    entrance=smooth(32,18,near)
    reef=reef+(smooth(1.45,3.9,np.abs(x-1.2*np.sin(z*.34))+.52*n4-.4*n3)-reef)*entrance
    reef*=1-.90*g(-47,65,12,23)
    reef*=1-.88*g(-66,-31,16,16)
    reef*=1-.85*g(111,108,14,14)
    h+=(n4*.29+n5*.137+n6*.063+n3*.29)*(.1+reef*1.26)
    h+=.034*np.sin(x*8.2+1.08*np.sin(z*1.46+x*.46)+n3*1.2+n2*.8)*(1-reef)
    h=np.where(h>-3.65,-3.65+1.60*np.tanh((h+3.65)/2.3),h)
    h=h.astype('f4')
    # Concavity supplements SSAO and holds distant crevices in shade.
    dy,dx=np.gradient(h,1/PPM)
    slope=np.hypot(dx,dy)
    normals=unit(np.stack([-dx,np.ones_like(h),-dy],axis=-1))
    prom=h-gaussian_filter(h,3)
    bowl=(h-gaussian_filter(h,13))*.16
    ao=np.clip(.895+prom*.92+bowl,.30,1)
    reef=np.maximum(reef,smooth(.38,1.1,slope))
    mask=np.stack([reef,ao,smooth(-1,1,n3*.55+n1*.45+n4*.19+n5*.24),np.clip(.55+n0*.25+n2*.18,0,1)],axis=-1)
    return h,normals,mask
def land():
    h,n,mask=synth()
    count=R*2//TILE
    tiles=TILE*PPM
    (ASSETS/'ocean'/'bathymetry.pdat').write_bytes(h.tobytes())
    np.savez(BASE/'build'/'terrain.npz',height=h,normal=n,mask=mask)
    t=grid(tiles,tiles,flip=True)
    for j in range(count):
        for i in range(count):
            row,col=j*tiles,i*tiles
            a=np.s_[row:row+tiles+1,col:col+tiles+1]
            z,x=np.mgrid[row:row+tiles+1,col:col+tiles+1]
            v=np.column_stack((x.ravel()/PPM-R,h[a].ravel(),z.ravel()/PPM-R))
            mesh('tile_%02d_%02d'%(i,j),v,t,n[a].reshape(-1,3),col=mask[a].reshape(-1,4),make_lod=False)
    b=Field()
    print('Height range',h.min(),h.max())
    for x,z in [(0,8),(0,0),(-6,-13),(-66,-31),(-47,65),(66,-5),(-121,35),(-18,-115),(103,-91),(111,108)]:
        print('[%d,%d]'%(x,z),round(float(b.floor(x,z)),2))
class Field:
    def __init__(self):
        p=np.load(BASE/'build'/'terrain.npz')
        self.h=p['height']
        self.n=p['normal']
        self.mask=p['mask']
    def sample(self,x,z,field):
        i=np.clip((np.asarray(x)+R)*PPM,0,N-1.01)
        j=np.clip((np.asarray(z)+R)*PPM,0,N-1.01)
        x0=i.astype('i4');z0=j.astype('i4')
        u=i-x0;v=j-z0
        if field.ndim>2:u=u[...,None];v=v[...,None]
        return (field[z0,x0]*(1-u)+field[z0,x0+1]*u)*(1-v)+(field[z0+1,x0]*(1-u)+field[z0+1,x0+1]*u)*v
    def floor(self,x,z):return self.sample(x,z,self.h)
if __name__=='__main__':land()

