"""Seven medusae. Each bell is a swept, scalloped shell. Oral arms are
independent frilled ribbons; marginal tentacles are tapered tubes."""
from nekton import *
from mammals import save
import nekton as N
JELLIES={
    40:("aurelia_aurita","Moon jelly",.235,1.96,28,.139,.66,4,.55,.61),
    41:("chrysaora_fuscescens","Pacific sea nettle",.423,1.87,20,2.34,2.4,4,.68,.37),
    42:("aequorea_victoria","Crystal jelly",.326,1.977,34,.72,.42,4,.52,.58),
    43:("phacellophora_camtschatica","Egg-yolk jelly",.241,1.87,19,1.72,1.56,8,.55,.47),
    44:("atolla_wyvillei","Crown jelly",.281,2.41,19,.66,.42,5,.84,.58),
    45:("stygiomedusa_gigantea","Giant phantom jelly",.57,1.92,0,.0,5.19,4,.49,.166),
    46:("tiburonia_granrojo","Big red jelly",.739,2.464,0,.0,.66,6,.79,.239)}
def geo(i,spec):
    key,eng,rise,angle,filaments,length,drop,count,saturation,pulse=spec
    start();m=N.m
    mri=2 if i==44 else 1
    random.seed(425+i*37)
    lobes=16 if i in [40,41,43] else (20 if i==44 else 26)
    rad=.5
    rows=24
    tt,phi=np.mgrid[.0003:1.:complex(rows+1),0:TAU:97j]
    a=tt*angle
    r=.5*np.sin(a)
    y=rise*(np.cos(a)-.47)
    r+=np.cos(phi*lobes)*.013*tt**6+np.sin(phi*6)*.015*tt**4
    y+=np.sin(phi*lobes+.1)*.026*tt**6+np.sin(phi*6)*.017*tt**4
    thicken=.008+np.maximum(.0,np.cos(a))*.026
    # The gelatinous cup and the more opaque stomach
    for j in range(2):
        radius=r-(thicken*np.sin(a) if j else 0.)
        yy=y-(thicken*np.cos(a)+.006 if j else 0.)
        v=np.stack([radius*np.cos(phi),yy,radius*np.sin(phi)],axis=-1)
        st=np.stack([phi/TAU,tt],axis=-1)
        m.surface(v,marks(j,tt,.776-j*.436),bool(j),st=st,close=True)
        if j==0:edge=v[-1]
    stroke(edge,.006 if i!=44 else .016,2,.9,6)
    stomach=.196 if i in [40,43] else (.34 if i in (45,46) else .144)
    organ(3,[0.,-.06,0.],[stomach,rise*.48,stomach],.83,mesh_res=24)
    if i==40:
        for j in range(4):
            a=j*pi*.5
            direction=rot(a)@X
            side=rot(a)@Z
            u=np.linspace(-2.11,2.11,22)[:,None]
            base=direction*.193+Y*.034
            p=base+.074*(np.cos(u)*direction+np.sin(u)*side)
            stroke(p,.018,6,.86,7)
    for j in range(count):
        ang=TAU*j/count
        t,s=np.meshgrid(np.linspace(0.,1.,42 if i!=45 else 78),np.linspace(-1.,1.,6),indexing='ij')
        wav=rr(0.,TAU)
        th=ang+np.sin(t*16.+wav)*.19+t*rr(-1.2,1.2)
        d=.041+.106*t+.042*np.sin(t*7+wav)
        w=.093*(.2+np.sin(t*pi)**.37)
        w*=.865+.165*np.sin(52*t+wav)
        if i==45:w*=1.5
        if i==42:w*=.56
        wriggle=(.04+.048*t)*np.sin(t*12.+wav+ang)
        curl=t*(9. if i!=45 else 26.)+ang*.52
        r=d+s*w*np.sin(curl)+.023*s*s*np.sin(57.*t+wav)
        z=s*w*np.cos(curl)+wriggle
        y=-.037-drop*t*rr(.81,1.08)+.021*s*s*np.sin(38.*t+ang)
        p=np.stack([r*np.cos(th)+z*np.sin(th),y,r*np.sin(th)-z*np.cos(th)],axis=-1)
        st=np.stack([s*.5+.5,t],axis=-1)
        m.surface(p,marks(4,t,j/count),st=st)
        if i in [41,43,45,46]:
            for ix in [0,-1]:stroke(p[:,ix],.005 if i!=45 else .009,7,j/count,4)
    for j in range(filaments):
        base=edge[round(j*96/filaments)]
        q=rr(.0,TAU)
        angle=TAU*j/filaments
        scale=length*rr(.58,1.3)
        if i==44 and j==0:scale*=6.
        u=np.linspace(.0,1.,24 if scale>.38 else 9)
        wig=(.016+.061*u)*np.sin(8.*u+q)
        r=(1.+.056*np.sin(q+u*13.))*(1.-.24*u)
        if i==44:r+=.53*u
        p=base*r[:,None]
        p[:,0]+=wig
        p[:,2]+=(.029*u+.006)*np.sin(q+19*u)
        p[:,1]-=scale*u
        stroke(p,rr(.0031,.0065)*(1.-.88*u),5,j/filaments,4)
    finish(key,eng,pulse,.84,1.,False,i)
def build():
    for i,s in JELLIES.items():geo(i,s)
    save()
if __name__=='__main__':build()

