"""Survey chart raster from the exact terrain played by the simulation."""
from meshlib import *
from scipy.ndimage import gaussian_filter
h=-np.load(BASE/'build'/'high_seas.npz')['height'][112:1553,112:1553]
h=gaussian_filter(h,.73)
y,x=np.gradient(h)
d=np.hypot(x,y)
ramp=[(0,'6db6a8'),(5,'398e91'),(13,'206277'),(24,'123d58'),(44,'0b2f48'),(68,'09243b'),(110,'071c33'),(170,'061425'),(215,'040c17')]
values=[t[0] for t in ramp]
colors=np.array([rgb(t[1]) for t in ramp])
c=np.stack([np.interp(h,values,col) for col in colors.T],axis=-1)
shade=np.tanh((x-y)*2.4)
c*=1.+.42*shade[:,:,None]
c+=.12*gaussian_filter(shade,8)[:,:,None]*np.array([.44,.84,.95])
for space,strength,w in [(6.,.084,.46),(24,.144,.48),(48,.082,.59)]:
    rem=np.abs(np.mod(h+space/2,space)-space/2)
    line=np.clip(1.18-rem/(np.minimum(.66,d+.001)*w+.003),0,1)
    c+=line[:,:,None]*strength*np.array([.36,.89,1.])
c+=np.random.default_rng(7217).normal(size=h.shape)[:,:,None]*.009
c=np.round(np.clip(c,0,1)*255).astype('u1')
(BASE/'build'/'atlas.data').write_bytes(c.tobytes())
print(c.shape)



