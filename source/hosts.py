"""Sculpt reef hosts and find a real exposed support near each fish's home."""
from benthos import Growth,concat,rotate,roll
from meshlib import *
from numpy import sin,cos,pi,sqrt
from scipy.ndimage import map_coordinates
from scipy.spatial import cKDTree
import functools
def build(t):
    out=Growth()
    count=[343,457,328][t]
    rng=np.random.default_rng(123534+t)
    rand=rng.random
    u=rng.uniform
    tmax=2*pi
    # Each arm grows from the rippled edge of the disc, around a small
    # unoccupied mouth. Store a travel coordinate and a root phase per arm.
    for j in range(count):
        angle=j*2.39996322973+.039*u(-1,1)
        rho=sqrt((j+.28)/count)
        irregular=1.+.099*sin(angle*3.0+1.4)+.066*cos(angle*5.73)+.038*cos(angle*8.+.133)
        origin=(.036+.221*rho)*irregular
        arc=.036+.021*cos(angle*3.+.84)*rho+.014*sin(5.*angle+rho)-.089*rho**3
        k=rand()
        freq=2.5+rand()*2.4
        phase=k*tmax
        height=(.144+.079*rand()-.037*rho+.024*cos(angle*4.)*rho)*[1.08,.87,1.31][t]
        steps=[0,.08,.19,.29,.38,.48,.59,.683,.742,.79,.829,.86,.884,.907,.929,.946,.962,.975,.986,.994,.9985,1.]
        s=np.array(steps)
        curvature=1.49+.41*sin(angle*4.)
        twist=s*freq+phase
        extend=.091*rho*s**curvature
        bend=(.012+.006*rand())*s*cos(twist)
        rad=origin+extend+bend-.022*cos(s*4.6+phase)*s
        y=arc+.018+height*(s+.033*sin(twist)*s)-.013*rho*s*s
        z=(.022+.007*rand())*s*sin(twist)+.009*rho*s*s*cos(7.*angle)
        spine=rotate(concat(rad,y,z),angle)
        spine[:,0]+=(.026+.017*cos(angle*4.8))*s**1.7
        spine[:,2]*=.852
        width=(.0071+.0036*rand())*(1.-.135*rho)
        taper=.97-.42*s
        if t==0:
            taper+=u(.49,1.23)*np.exp(-((s-.91)/.089)**2)+.03*np.exp(-((s-.578)/.21)**2)
        if t==1:taper+=.18*s+.08*sin(4.*s)
        if t==2:taper=.85-.31*s+.23*np.exp(-((s-.879)/.091)**2)
        # Close as a hemisphere. Preserve the smooth, enlarged neck and a
        # small terminal nipple without a cone when viewed through the lens.
        start=14 if t==0 else 16
        neck=taper[start]
        angle_cap=np.clip((s[start:]-s[start])/(1.-s[start]),0.,1.)
        taper[start:]=neck*sqrt(np.maximum(.00005,1.-angle_cap**2.03))
        taper[-1]=.004
        taper[:3]*=[1.17,1.10,1.06]
        color=concat(s,rho,k,.51+.489*rand())
        out.tube(spine,width*taper,12 if t==0 else 10,color)
    a,h=np.mgrid[0:2*pi:161j,0:1:27j]
    a=a.T;h=h.T
    d=.201+.045*sin(pi*h)+.015*(h-.5)+.009*sin(38*a+3*h)+.018*cos(a*4+2*h)
    r=d*(1.-np.maximum(h-.70,.0)**1.7*7.61)
    y=-.259+.309*h+(.018*cos(a*3.0+.84)+.024*sin(a*5))*(1.-h*.73)
    shape=concat(r*cos(a),y,-.871*r*sin(a))
    color=concat(h,.54+.36*sin(a*6.),.53+.39*sin(a*39.),.14)
    out.patch(shape,color)
    # Folds and the oral groove are separate from the tentacles.
    for i in range(2):
        out.ellipsoid([.0,.047,.011*(i-.5)],[.047,.017,.008],[.9,.21,.031,.115],22,12)
    out.finish('nursery_%d'%t)

if __name__=='__main__' and 'shape' in sys.argv:
    for i in range(3):build(i)


def grab(f):return struct.unpack('<I',f.read(4))[0]
@functools.lru_cache(None)
def form(model):
    buf=(STAGE/(model+'.pm')).read_bytes()
    n=struct.unpack_from('<I',buf)[0]
    return np.frombuffer(buf,offset=16,count=n*3,dtype='<f4').reshape(n,3)
def anchors():
    data=json.loads((ASSETS/'ocean/routes.json').read_text('utf8'))
    rows={i:d for i,d in enumerate(data) if d['k'].startswith('amphiprion_') or d['k']=='kakurekumanomi'}
    points=np.array([p['at'] for p in rows.values()])[:,[0,2]]
    # Rasterize the real crown of each supporting rock and complete a small
    # height patch with sand samples. Avoid grass, branching fans and sponges.
    rng=np.random.default_rng(1554)
    p0,p1=np.mgrid[-1:1:71j,-1:1:71j]
    offsets=np.stack((p0,p1),axis=-1).reshape(-1,2)
    xs=points[:,0,None]+offsets[:,0]
    zs=points[:,1,None]+offsets[:,1]
    heights=np.full_like(xs,-300.)
    for stem,dim,scale in [('bathymetry',1537,3),('offshore',1665,1)]:
        field=np.fromfile(ASSETS/'ocean'/(stem+'.pdat'),dtype='<f4').reshape(dim,dim)
        idx=(np.abs(points).max(axis=-1)<255.5)==(scale==3)
        heights[idx,:]=map_coordinates(field,np.stack((zs[idx],xs[idx]))*scale+dim//2,order=1)
    water=heights.copy()
    def per_model(name):
        with (ASSETS/'ocean'/(name+'.pdat')).open('rb') as f:
            keys=[f.read(grab(f)).decode('utf8') for i in range(grab(f))]
            for i in range(grab(f)):
                cx,cz,key,tier,n=struct.unpack('<4iI',f.read(20))
                ar=np.frombuffer(f.read(n*64),dtype='f4').reshape(n,16)
                if min(np.sum((points-[cx*14+7,cz*14+7])**2,axis=1))>340.:continue
                model=keys[key]
                if model.startswith('c_grass'):continue
                for j in np.flatnonzero(((ar[:,None,[3,11]]-points[None,:,:])**2).sum(axis=2).min(axis=1)<55.):
                    mat=ar[j,:12].reshape(3,4)
                    verts=form(model)
                    d=np.linalg.norm(mat[:,0])*.9+1.5
                    for q in np.flatnonzero(np.linalg.norm(points-ar[j,[3,11]],axis=1)<d):
                        v=verts@mat[:,:3].T+mat[:,3]
                        pixel=np.round((v[:,[0,2]]-points[q]+1.)*35.).astype('int32')
                        use=(pixel.min(axis=1)>=0)&(pixel.max(axis=1)<71)
                        if not use.any():continue
                        slots=pixel[use,0]*71+pixel[use,1]
                        np.maximum.at(water[q],slots,v[use,1])
                        if model.startswith('r_') or model.startswith('c_brain'):
                            np.maximum.at(heights[q],slots,v[use,1])
    per_model('colonies');per_model('banks')
    from scipy.ndimage import maximum_filter
    heights=maximum_filter(heights.reshape(-1,71,71),(1,5,5)).reshape(-1,5041)
    water=maximum_filter(water.reshape(-1,71,71),(1,4,4)).reshape(-1,5041)
    records=[]
    for i,(idx,row) in enumerate(rows.items()):
        a=row['at']
        scale=float(rng.uniform(.85,1.16))
        if i==0:scale=1.19
        distance=np.linalg.norm(offsets,axis=1)
        best=1.e6
        for j in np.flatnonzero(distance<.659)[::5]:
            d=(p0-offsets[j,0])**2+(p1-offsets[j,1])**2
            d=d.ravel()
            area=d<(.291*scale)**2
            foot=d<(.152*scale)**2
            cap=heights[i,foot]
            h=np.quantile(cap,.77)+.034
            other=water[i,area]
            hit=np.mean(other>h+.11)
            gap=np.mean(cap<h-.125)
            slope=min(.7,np.std(cap))
            premium=max(0.,abs(h+.36-a[1])-.36)
            penalty=hit*4.42+slope*.91+gap*.37+distance[j]*.39+premium*.52-h*.048
            if row['zone']=='A' and i==0:penalty+=.39*np.linalg.norm(offsets[j]-[.06,.28])
            if penalty<best:
                best=penalty;choice=[xs[i,j],h,zs[i,j],hit,gap]
        x,y,z,hit,gap=choice
        if idx==list(rows)[0]:print('First anchor %.3f %.3f %.3f'%(x,y,z))
        record=dict(school=idx,key=row['k'],point=[round(float(v),4) for v in [x,y,z]],size=round(scale,4),shape=i%3,angle=round(float(rng.uniform(-math.pi,math.pi)),4),hue=[0,2,1,3,0,4,2,3,4,2,0,1,3,4,3,1,0][i])
        records.append(record)
        print(row['zone'],idx,row['k'],record['point'],'occlusion %.2f step %.2f'%(hit,gap))
    json_file(ASSETS/'ocean'/'hosts.json',records)

if __name__=='__main__' and 'place' in sys.argv:anchors()

