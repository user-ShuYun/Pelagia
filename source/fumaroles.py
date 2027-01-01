"""A field of black smokers in a flooded caldera. Hollow chimneys, brittle
basalt, bacterial mats, tubeworm bushes and mussel beds have real geometry.
Per-outlet records drive the runtime hydrothermal particle simulation.
"""
from sculpt import *
from land import Field
from scipy.ndimage import gaussian_filter1d
random.seed(51981)
rng=np.random.default_rng(9131)
f=Field()
origin=A([111.,-145.,108.])
m=Form()
outlets=[]
bounds=[]
warm=[]
colonies=[]
def pos(x,z):
    return A([x,f.floor(x+origin[0],z+origin[2])-origin[1]-.16,z])
def splotch(c,rad,n=16,h=11):
    v,t,uv=sphere(n,h)
    ph=rng.random(4)*6.28
    rough=.14*np.sin(v[:,0]*8+ph[0]+np.sin(v[:,1]*6))+.11*np.cos(v[:,2]*8+ph[1])+rng.uniform(-.052,.052,len(v))
    v=v*rad*(1+rough[:,None])
    m.add(v+c,t,style(0,rr(.48,.77)),st=uv)
def stack(b,h,r,firing):
    # Swept column of precipitated sulfides with a broken mineral lip.
    n,k=27,round(16+5*h)
    ph=rr(.0,TAU)
    t=np.linspace(.0,1.,k)
    v=np.linspace(.0,TAU,n+1)[None,:]
    u=t[:,None]
    lean=A([rr(-.12,.12),0.,rr(-.12,.12)])
    centres=b+Y*u*h+lean*h*u+X*np.sin(5*u+ph)*r*.13+Z*r*np.cos(7*u+ph)*.27
    noise=rng.uniform(-1.,1.,(k,n+1))
    noise[:,-1]=noise[:,0]
    ridge=.087*np.sin(v*7+u*4+ph)+.082*np.sin(v*11-u*8+ph*2)+.19*np.sin(v*3+ph+u*.98)
    folds=.111*np.sin(u*67+h+v*0)+.08*noise+.126*np.sin(u*19.+v*3.)
    radius=r*(1.+ridge+folds)*(1.61-.989*(u**.59)-.208*u**5)
    unitdirs=np.stack([np.cos(v),v*0,np.sin(v)],axis=-1)
    vtx=centres[:,None,:]+unitdirs*radius[...,None]
    vtx[...,1]+=noise*r*.165
    vtx[...,1]+=.13*r*np.sin(v*5+h)
    # lip, throat and occluded aperture
    vtx=np.concatenate([vtx,vtx[[-1]]*.64+centres[-1]*.36,centres[-1]+unitdirs*r*.26-Y*.22,centres[-1]+unitdirs*r*.08-Y*.66],axis=0)
    uv=uv_grid(k+3,n+1)
    cc=np.zeros([k+3,n+1,4]);cc[:]=style(0,.89)
    cc[:k,:,1]=np.clip(.64+folds*.73+u*.23,.15,1.)
    cc[:k,:,2]=np.clip(u*.77+noise*.164+.09,.0,1.)
    cc[-4:,:,2]=.94
    cc[-2:,:,1]=.16
    if firing:
        cc[-5:,:,3]=np.array([.02,.13,.71,1.,.26])[:,None]*rr(.41,1.)
        outlets.append([*centres[-1],r*.49,rr(.75,1.21),rr(.04,.98),rr(0.,6.28)])
    m.surface(vtx,cc,True,st=uv,close=True)
    for s in np.linspace(.1,.96,max(2,round(h*1.39))):
        ix=int(s*(k-1))
        bounds.append([*centres[ix],float(radius[ix].mean())*.92,max(.48,r*.84)])
    for j in range(random.randrange(6,16)):
        ix=random.randrange(1,k-3)
        p=vtx[ix,random.randrange(n)]
        s=rr(.13,.37)*r
        splotch(p,[s,s*rr(.63,1.82),s],10,6)
        if rr(0,1)<.09:colonies.append([*p,rr(.23,.61)])
    return centres[-1]
def cluster(x,z,h,r):
    root=pos(x,z)
    splotch(root,[r*2.84,r*1.19,r*2.41],26,16)
    head=stack(root,h,r,True)
    warm.append([*head,rr(.51,1.47)])
    for j in range(random.randrange(4,8)):
        angle=j*2.39
        off=A([np.cos(angle),0.,np.sin(angle)])*rr(.86,1.78)*r
        q=root+off
        r1=r*rr(.289,.84)
        top=stack(q,h*rr(.174,.86),r1,j%2==0)
        if j in [2,5]:colonies.append([*top,rr(.36,.81)])
    for j in range(32):
        off=rr(.0,TAU)
        d=rr(.88,3.3)*r
        c=pos(x+np.cos(off)*d,z+np.sin(off)*d)
        sz=rr(.194,.654)*r
        splotch(c,[sz*1.35,sz*rr(1.,1.76),sz],13,7)
        if j%5==0:colonies.append([*(c+Y*sz),rr(.34,1.2)])
def tubeworms():
    # Each worm is built around a curving tube and a double red branchial fan.
    for i,r in enumerate(colonies):
        base=A(r[:3]);s=r[3]
        if i%3==1:
            for j in range(16):
                p=base+A([rr(-1.,1.),rr(-.12,.12),rr(-1.,1.)])*s*.44
                m.ellipsoid(p,[.063,.134,.051],style(3,.8),8,5,rot(rr(.0,TAU),Y)@rot(rr(.22,1.3),Z))
            continue
        for j in range(random.randrange(11,24)):
            angle=j*2.399
            d=rr(.07,.47)*s
            side=X*np.cos(angle)+Z*np.sin(angle)
            p0=base+side*d-Y*s*.18
            length=s*rr(.45,1.18)
            radius=rr(.017,.039)*np.sqrt(s)
            p1=p0+Y*length*.42
            p2=p0+Y*length+side*d*.91+X*rr(-.079,.079)
            phase=rr(.0,1.)
            m.tube([p0,p1,p2],[radius,radius*.8,radius*.77],style(1,rr(.33,.93),phase),6)
            end=unit(p2-p1)
            k=rr(.066,.198)*np.sqrt(s)
            for sign in [-1,1]:
                tilted=unit(end+side*sign*rr(.08,.27))
                m.tube([p2,p2+tilted*k*.43,p2+tilted*k],[radius*.7,radius*.92,radius*.12],style(2,.92,phase,rr(.34,.93)),5)
def build():
    for row in [(-3.8,1.,7.87,1.12),(3.76,4.31,4.33,.811),(1.39,-4.17,11.58,1.54),(-8.6,-4.25,6.92,.84),(8.5,.72,8.4,1.28),(-1.67,6.93,2.07,.612),(-8.6,7.7,4.14,.91),(8.91,10.75,3.7,.667),(1.3,-11.85,6.28,1.08),(-13.8,-11.45,9.76,1.26),(14.8,-7.64,4.63,.634)]:
        cluster(*row)
    for i in range(54):
        x,z=rr(-11.,12.),rr(-5.,13.)
        colonies.append([*pos(x,z),rr(.42,1.26)])
    tubeworms()
    m.finish("smokers",True)
    json_file(ASSETS/'ocean/vents.json',{'base':origin.tolist(),'plumes':np.round(outlets,4).tolist(),'light':np.round(warm,4).tolist(),'shells':np.round(bounds,4).tolist()})
    print(len(outlets),'outlets',len(bounds),'collision nodes',len(colonies),'animal beds')
if __name__=='__main__':build()

