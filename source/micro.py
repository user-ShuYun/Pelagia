"""Surface micro-height fields: corallites, a labyrinthine meander, overlapping
scales, and sponge pores. All values are procedural scalar shader data."""
from meshlib import *
from scipy.ndimage import gaussian_filter,map_coordinates
from scipy.spatial import cKDTree
from numpy import sin,cos,pi
N=1024
rng=np.random.default_rng(5056)
y,x=np.mgrid[:N,:N]
def noise(k):
    v=gaussian_filter(rng.normal(size=(N,N)),k,mode='wrap')
    return v/np.std(v)
def cups():
    dots=[]
    for i in range(30):
        for j in range(26):
            dots.append([(i+roll(-.28,.28))/30,(j+(i%2)*.5+roll(-.28,.28))/26])
    dots=np.mod(dots,1.)
    d,idx=cKDTree(dots,boxsize=1.).query(np.stack([y/N,x/N],-1),k=2)
    edge=2*d[...,0]/np.maximum(d[...,1]+d[...,0],1e-6)
    w=dots[idx[...,0]]
    ang=np.arctan2(np.mod(y/N-w[...,0]+.5,1.)-.5,np.mod(x/N-w[...,1]+.5,1.)-.5)
    return (.23+.42*np.exp(-((edge-.68)/.26)**2)-.19*np.exp(-(edge/.18)**2)+.15*cos(ang*14+edge)*sin(edge*pi)+noise(.61)*.058+noise(7)*.052)
def roll(a,b):return rng.uniform(a,b)
def labyrinth():
    # Narrow-band lateral inhibition creates winding ridges and ring islands.
    q=rng.normal(size=(256,256))
    for i in range(65):
        a=gaussian_filter(q,1.56,mode='wrap')
        b=gaussian_filter(q,3.5,mode='wrap')
        q=np.tanh((a-b*1.17)*6.)
    m=map_coordinates(gaussian_filter(q,1.24,mode='wrap'), [y/4,x/4],order=3,mode='grid-wrap')
    dy,dx=np.gradient(m)
    rays=noise(.93)*.038+np.cos(noise(15)*6.)*.045
    return .43+.32*m+np.hypot(dx,dy)*.9+rays
def scales():
    # overlapping cycloid scales
    rows=48
    v=y/N*rows; u=x/N*40
    profile=np.zeros_like(u)
    for i in range(-1,2):
        j=np.floor(v)+i
        q=np.abs(v-j-.5)
        r=np.mod(u+j*.5,.9999999)
        phi=r+.35*q*q
        phi=phi-np.floor(phi)
        p=np.clip(1.-q*q*1.27,0,1)**2
        profile+=p*(.18+phi**2*.32+.21*np.exp(-((phi-.91)/.09)**2)-.16*np.exp(-((phi-.045)/.067)**2)+.037*sin(phi*45))
    return profile+noise(.58)*.046
def pores():
    dots=rng.random((1708,2))
    sizes=rng.uniform(.002,.012,len(dots))
    d,i=cKDTree(dots,boxsize=1.).query(np.stack([y/N,x/N],-1))
    q=d/sizes[i]
    return .5+.12*np.exp(-((q-1.01)/.26)**2)-.47*np.exp(-(q/.81)**4)+.065*noise(1.21)+.074*noise(.62)
if __name__=='__main__':
    out=np.stack([cups(),labyrinth(),scales(),pores()],axis=-1)
    (BASE/'build'/'micro.data').write_bytes((np.clip(out,0,1)*255.+.5).astype('u1').tobytes())
