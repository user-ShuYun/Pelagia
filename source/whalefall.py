"""Articulated baleen whale skeleton on a silty terrace. A single skull,
a loose lower jaw, individual vertebrae, rib pairs and separated pectorals
support colonies of bone worms. No skinned carcass or gore."""
from sculpt import *
from offshore import Offshore
from scipy.interpolate import CubicSpline
random.seed(96034)
f=Offshore()
origin=A([233.,-189.,489.])
m=Form()
sites=[];protect=[]
def floor_at(x,z):
    return f.floor(x+233.,z+489.)+189.
def tag(kind=0):
    return style(kind,rr(.68,1.),rr(.14,.92),rr(.01,.93))
def spline(path,r,t=12,steps=23,kind=0,scale=1.,coll=False):
    path=np.asarray(path);d=np.linspace(0,1,len(path));u=np.linspace(0,1,steps)
    shape=CubicSpline(d,path)(u)
    radius=PchipInterpolator(d,np.broadcast_to(r,len(path)))(u)
    m.tube(shape,radius,tag(kind),t,True,scale)
    if coll:
        for p,size in zip(shape[::3],radius[::3]):
            protect.append([*p,max(size,.147)])
    if kind==0 and rr(0.,1.)<.62:
        i=random.randrange(len(u)//5,4*len(u)//5)
        sites.append(shape[i]+Y*(radius[i]*.9))
    return shape
def shell(c,r,basis=None,kind=0,sides=18):
    m.ellipsoid(c,r,tag(kind),sides,sides//2,basis)
def body():
    # The caudal section follows the relief instead of standing on end.
    cx=np.linspace(0.,1.,49)
    def spine(s):
        x=-4.93+s*14.59
        z=.17*np.sin(10*s)-1.51*s**3+.27*np.sin(3.7*s)
        y=floor_at(x,z)+.17+1.88*(1.-np.minimum(1.,np.maximum(0.,(s-.1)*1.84))**1.58)**2+.126*(1.-s)
        return A([x,y,z])
    for j,u in enumerate(cx):
        p=spine(u)
        tangent=unit(spine(u+.003)-spine(u-.003))
        t=unit(np.cross(tangent,Y));a=unit(np.cross(t,tangent))
        r=.261*(1.-u**2)*(.9+.18*np.sin(5.*u))+.038
        # The centrum has concave ends and raised annular rims.
        path=p+np.asarray([-.142,-.137,-.107,.0,.097,.131,.141])[:,None]*tangent
        m.tube(path,[r*.91,r*1.08,r*1.09,r*.84,r*1.,r*1.088,r*.85],tag(),20,True)
        protect.append([*p,r])
        for side in [-1,1]:
            b=p+t*side*r*.73
            m.tube([b,b+a*r*.84,b+a*r*1.5-t*side*r*.31,p+a*r*1.44],[r*.32,r*.34,r*.21,r*.24],tag(),10,True)
            if j<39:
                root=p+t*side*r*.78-a*r*.23
                m.tube([root,root+t*r*side*1.17,root+t*r*side*1.65+X*.083],[r*.39,r*.27,r*.21],tag(),9,True,.65)
        if j<40:
            h=r*(1.27+1.12*np.sin(4*u))
            spinebase=p+a*r*1.3
            m.tube([spinebase,spinebase+a*h*.5+X*.117,spinebase+a*h+X*.21],[.072,.105,.051],tag(),11,True,.39)
        if j%3==0:sites.append(p+t*r)
        if j<3 or j>16:continue
        # Rib arches: irregular spacing, three fractured ribs and one fallen pair.
        f0=(j-3)/13.
        width=1.37+.73*np.sin(pi*f0*.83)
        drop=1.7+.48*np.sin(pi*f0)
        for side in [-1,1]:
            base=p+t*side*(r*.84)+a*.143
            phase=np.linspace(.0,2.27,7)
            if (j==8 and side==1) or (j==12 and side==-1):phase*=.56
            if j==15 and side==1:phase*=.38
            if j==4 and side==-1:phase*=.86
            z=width*np.sin(phase)
            y=.26*np.sin(phase*1.8)-drop*(1.-np.cos(phase))*.65
            x=np.linspace(0.,.56+.31*f0,7)
            q=base+X*x[:,None]+Y*y[:,None]+t*side*z[:,None]
            q[:,1]=np.maximum(q[:,1],floor_at(q[:,0],q[:,2])-.02)
            spline(q,[.092,.081,.069,.061,.062,.059,.048],11,27,scale=.89,coll=True)
    for j in range(4):
        tx=rr(-1.,4.5)
        z=rr(1.85,3.)
        t=np.linspace(0,pi,9)
        x=tx+1.63*np.cos(t);z=z+.84*np.sin(t)
        p=np.stack([x,floor_at(x,z)+.044,z],axis=-1)
        spline(p,[.071]*6+[.064,.058,.041],9)
def skull():
    # The rostrum and paired maxillae are longer than the braincase.
    c=A([-5.41,1.553,.021])
    shell(c,[1.026,.731,.906],rot(.19,Z))
    shell(c+Y*.34-X*.34,[.91,.589,.641],rot(.18,Z))
    spline([c-X*.44+Y*.76,[-6.17,1.83,0],[-7.19,1.26,.0],[-8.1,.97,.12],[-9.11,.83,.206],[-10.28,.635,.18]],[.31,.263,.196,.173,.111,.037],18,38,coll=True)
    for s in [-1,1]:
        t=Z*s
        p=c+t*.764
        # Arches surrounding each orbit
        spline([c+Y*.47+t*.17,p+Y*.47,p+t*.481+Y*.226,p+t*.56-Y*.162,p+t*.346-Y*.472,p-t*.23-Y*.53],[.37,.369,.21,.139,.21,.211],18,27,coll=True)
        spline([p+t*.34+Y*.21,p+t*.31-X*.57+Y*.28,p-X*1.04-Y*.036,p-X*1.52-Y*.069],[.18,.201,.143,.085],15)
        shell(p-X*.31+Y*.183,[.711,.412,.534],rot(-s*.27,Y))
        shell(p-X*.63-Y*.066,[.237,.198,.163],rot(s*.41,Y),1)
        shell(p-X*.61-Y*.234+t*.147,[.337,.136,.27],rot(s*.41,Y))
        q=[c+t*.66,[-6.26,1.67,s*.89],[-7.19,1.173,s*.638],[-8.32,.899,.127+s*.446],[-9.17,.766,.17+s*.232],[-10.23,.644,.172+s*.071]]
        spline(q,[.488,.375,.271,.239,.148,.036],18,42,scale=.61,coll=True)
        spline([c+t*.61+Y*.64,[-6.44,2.05,s*.352],[-7.266,1.446,.056+s*.312],[-8.786,.97,.128+s*.116]],[.173,.153,.117,.025],13)
        # Detached curving dentary. No teeth on a baleen whale.
        x=np.linspace(-5.073,-10.64,15)
        u=np.linspace(.0,1.,15)
        z=s*(1.5+.61*np.sin(pi*u)-1.374*u*u)+.193*u
        if s==1:z+=.62*u
        y=floor_at(x,z)+.142+.56*(1.-u)**7+.14*np.sin(u*5)
        spline(np.stack([x,y,z],axis=-1),np.linspace(.194,.103,15),15,43,scale=.84,coll=True)
        p=A([x[0],y[0],z[0]])
        shell(p,[.31,.33,.241])
        shell(p+Y*.21-X*.31,[.236,.33,.167])
    for i in range(6):
        q=A([-4.99-i*.031,1.82,-.747+i*.264])
        protect.append([*q,.78])
def flippers():
    for s in [-1,1]:
        base=A([-3.976,0.,s*2.22])
        base[1]=floor_at(base[0],base[2])+.21
        # Broad fan of scapula, two long arm bones, hand, finger segments
        for j in range(9):
            angle=(j-4)*.235
            p=base+X*math.cos(angle)*.89-Y*.036+Z*math.sin(angle)*.719
            spline([base,(base+p)*.5-Y*.051,p],[.071,.109,.126],8,8,scale=.42)
        elbow=base+Z*s*.79-X*.38
        wrist=elbow+Z*s*.69+X*.23
        spline([base,elbow],[.17,.156],13,6,coll=True)
        for q in [-1,1]:
            spline([elbow+q*X*.09,lerp(elbow,wrist,.54)+X*q*.145,wrist+q*X*.121],[.089,.053,.081],11,7)
        for j in range(5):
            direction=unit(X*(j-1)*.219+Z*s)
            p=wrist+X*(j-2)*.126
            for h in range(6-abs(j-2)):
                q=p+direction*(.231-h*.019)
                a=1.-h*.116
                r=.059*a
                spline([p,(p+q)*.5,q],[r,.61*r,r],8,5)
                p=q+direction*.012
def worms():
    for i,p in enumerate(sites):
        for j in range(random.randrange(5,19)):
            x=unit(A([rr(-.65,.65),1.,rr(-.65,.65)]))
            root=p+X*rr(-.096,.096)+Z*rr(-.096,.096)-Y*.026
            q=root+x*rr(.061,.147)
            m.rod(root,q,.0091,tag(2),5,False)
            for s in [-1,1]:
                m.tube([q,q+x*.041+X*s*.011,q+x*.075+X*s*.024],[.006,.012,.002],tag(3),4)
    # Pods of ivory squat lobsters near the displaced ribs
    for j in range(32):
        x=rr(-7.8,4.9);z=rr(1.0,4.1)
        p=A([x,floor_at(x,z)+.063,z])
        rot0=rot(rr(0,TAU))
        fwd=rot0@X;lat=rot0@Z
        size=rr(.66,1.26);fwd*=size;lat*=size
        shell(p,A([.125,.057,.089])*size,rot0,4,13)
        for side in (-1,1):
            for a in range(4):
                c=p+fwd*(.043-.038*a)
                q=c+lat*side*(.192-a*.014)+fwd*(.07-.048*a)+Y*.052
                m.tube([c,q,q+lat*side*.063-Y*.116],[.017,.013,.005],tag(4),5)
            shell(p+fwd*.101+lat*side*.049+Y*.038,.0177*size,kind=1,sides=8)
            q=p+fwd*.187+lat*side*.168
            m.tube([p,p+lat*side*.154+Y*.056,q,q+fwd*.1],[.019,.019,.026,.015],tag(4),7)
            shell(q+fwd*.112,[.056,.035,.034],rot0,4,9)
            m.rod(p+fwd*.13,p+fwd*.34+lat*side*.197+Y*.14,.004,tag(4),4)
def build():
    body();skull();flippers();worms()
    m.finish('whalefall')
    json_file(ASSETS/'ocean/whalefall.json',dict(base=origin.tolist(),spheres=np.round(protect,4).tolist()))
if __name__=='__main__':build()

