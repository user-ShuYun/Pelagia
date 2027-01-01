"""Bake one periodic deep-water wave field. Each texel stores focused flux
and the two components of the gradient of the free surface. Texture data,
not screen-space painted caustics: every submerged object shares a world grid."""
from meshlib import *
from scipy.ndimage import gaussian_filter
from scipy.fft import irfft2
from time import perf_counter
rng=np.random.default_rng(72983)
frames=120; period=7.5
N=512
K=1024
L=8.0
def field():
    fx,fy=np.meshgrid(np.fft.rfftfreq(K)*K,np.fft.fftfreq(K)*K)
    freq=np.sqrt(fx*fx+fy*fy)
    ang=rng.uniform(0,2*np.pi,freq.shape)
    b=(rng.normal(size=freq.shape)+1j*rng.normal(size=freq.shape))
    # A cross sea. The low-frequency swell carries shorter capillary ridges.
    spread=.5+.5*np.abs(.95*fx+.25*fy)/np.maximum(1,freq)
    falloff=1/np.maximum(freq,1)**2.20
    rolloff=np.exp(-(freq/17.)**4)*np.exp(-(2.5/np.maximum(.01,freq))**3)
    H=b*spread*falloff*rolloff
    w=np.sqrt(9.81*2*np.pi*freq/L)
    phase=2*np.pi*np.rint(w/(2*np.pi)*period)*np.where(fx+.38*fy<0,-1.,1.)
    scale=.077/irfft2(H*1j*fx).std()
    x0,z0=np.meshgrid(np.arange(K,dtype='f4')*N/K,np.arange(K,dtype='f4')*N/K)
    x0=x0.ravel();z0=z0.ravel()
    sl=np.s_[:48,:48]
    h0=np.s_[-48:,:48]
    def part(h):
        a=np.zeros((K,K//2+1),dtype='c8')
        a[sl]=h[sl];a[h0]=h[h0]
        return a
    hx=part(H*(scale*1j*fx));hz=part(H*(scale*1j*fy))
    step=part(np.exp(1j*phase/frames))
    for i in range(frames):
        dx=irfft2(hx,workers=2); dz=irfft2(hz,workers=2)
        # Project refracted rays onto a representative bottom plane. Bilinear
        # splatting conserves energy, and the wrap keeps the flux continuous.
        X=x0+dx.ravel()*(N/L*1.4);Z=z0+dz.ravel()*(N/L*1.4)
        ix=np.floor(X).astype('i4');iy=np.floor(Z).astype('i4')
        a=X-ix;b=Z-iy
        accum=0
        for j in range(2):
            for k in range(2):
                idx=((ix+j)&(N-1))+N*((iy+k)&(N-1))
                accum+=np.bincount(idx,(a if j else 1-a)*(b if k else 1-b),minlength=N*N)
        f=gaussian_filter(accum.reshape(N,N)*(N/K)**2,sigma=.95,mode='wrap')
        if i%30==0:print('Sea sample',i, 'Flux quantiles',np.round(np.quantile(f,[0,.1,.5,.9,.98,.999]),2))
        yield np.stack([np.sqrt(np.clip(f/7,0,1)),dx[::2,::2]*1.55+.5,dz[::2,::2]*1.55+.5],-1)
        hx*=step;hz*=step
def noise(density):
    n=1024
    freq=np.hypot(*np.meshgrid(np.fft.rfftfreq(n)*n,np.fft.fftfreq(n)*n))
    v=rng.normal(size=freq.shape)+1j*rng.normal(size=freq.shape)
    y=irfft2(v/np.maximum(freq,1)**1.7*np.exp(-((density+.01)/np.maximum(freq,.2))**2))
    return .5+.21*y/np.std(y)
def run():
    path=BASE/'build'/'wave.data'
    t=perf_counter()
    with path.open('wb') as f:
        f.write(struct.pack('<II',N,frames))
        for a in field():
            f.write((np.clip(a,0,1)*255+.5).astype('u1').tobytes())
    strip=np.stack([noise(2.75),noise(7),noise(24),noise(100)],axis=-1)
    (BASE/'build'/'fractal.data').write_bytes((np.clip(strip,0,1)*255+.5).astype('u1').tobytes())
    print('Wave field baked',round(perf_counter()-t,1),'s.')
if __name__=="__main__":run()

