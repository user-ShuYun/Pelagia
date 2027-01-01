"""Analytic marine anatomy. Coordinates are normalized to overall length,
head towards +X. Parametric cross sections, paired foils, gill slits & mouth
features use consistent IDs across species, including articulated joints."""
from sculpt import *
import math
import json
special={}
def marks(group=0,bend=.0,extra=.5,piv_y=0.):
    a,b=np.broadcast_arrays(np.array(bend),np.array(extra))
    return np.stack([0*a+group/16.,a,a*0.+piv_y+.5,b],axis=-1)
def curve(points,samples):
    q=A(points)
    t=np.linspace(q[0,0],q[-1,0],samples)
    return PchipInterpolator(q[:,0],q[:,1:],axis=0)(t)
def polar(res):
    t=np.linspace(0,TAU,res+1)[None,:,None]
    return np.cos(t),np.sin(t)
def organ(group,position,size,detail=.5,angles=None,pivot=None,mesh_res=16):
    p=position
    w=A([0.,0.]) if pivot is None else A(pivot)[[0,2]]
    m.ellipsoid(A(p),A(size),marks(group,0.,detail),mesh_res,mesh_res//2,angles,w)
def stroke(path,radius,group,detail=.5,res=8,cap=False):
    m.tube(path,radius,marks(group,.0,detail),res,cap)
def eye(p,n,sz,iris=.55,reflect=True):
    p=A(p);n=unit(A(n))
    a,b,n=orient(n)
    basis=np.column_stack([a,b,n])
    organ(0,p-n*sz*.28,[sz*1.39,sz*1.28,sz*.83],.41,basis)
    organ(10,p+n*sz*.14,[sz*1.12,sz*1.02,sz*.745],iris,basis,mesh_res=22)
    organ(6,p+n*sz*.66,[sz*.85,sz*.83,sz*.45],.14,basis,mesh_res=22)
    if reflect:organ(11,p+n*sz*1.095+Y*sz*.253+X*sz*.124,[sz*.114,sz*.104,sz*.078],.51,basis,mesh_res=8)
def foil(sections,group=4,samples=19,res=14,hinge=None,camber=.0,encoding=None,bias=.0):
    # Each sample row describes span, leading x, trailing x, y, z and
    # half thickness of the foil. Ring endpoints wrap to avoid seams.
    sec=curve(sections,samples)
    lead,trail,h,off,thick=sec.T
    root=A([.5*(lead[0]+trail[0]),h[0],off[0]]) if hinge is None else A(hinge)
    center=np.stack([lead*.5+trail*.5,h,off],axis=-1)
    tangent=unit(np.gradient(center,axis=0))
    plane=unit(np.cross(tangent,X))[:,None,:]
    co,si=polar(res)
    chord=(lead-trail)[:,None,None]
    u=si*(1.+.41*co)
    v=center[:,None,:]+X*chord*co*.5+plane*(u*thick[:,None,None]+(.24-co*co*.25)*chord*camber)
    st=uv_grid(samples,res+1)
    st[...,0]=(1.-co[...,0])*.5
    frac=st[...,1]
    if encoding is None:tag=np.clip(.52+v[...,1]*4.5+bias,0.,1.)
    else:tag=encoding(st,v)
    m.surface(v,marks(group,frac,tag,root[1]),st=st,w=root[[0,2]],close=True)
def start():
    global m
    m=Form()
    random.seed(759)
def finish(key,english,freq=.47,amp=.77,wave=1.07,flat=False,skin=0):
    name='anatomy_'+key
    special[key]=dict(english=english,frequency=freq,amp=amp,wave=wave,flat=flat,skin=skin,model=name)
    m.finish('f_'+name,lod=True,weighted=True)

class Body:
    def __init__(self,stations,skin=0,n=77,k=54):
        # distance from snout, half width, half height, vertical offset
        self.stations=A(stations)
        self.fn=PchipInterpolator(*[self.stations[:,0],self.stations[:,1:]],axis=0)
        self.skin=skin
        self.start=stations[0][0]
        self.end=stations[-1][0]
        tt=np.linspace(.0,1.,n)
        us=(.5-.5*np.cos(pi*tt))*(self.end-self.start)+self.start
        theta=np.linspace(.0,TAU,k+1)
        self.u,self.a=np.meshgrid(us,theta,indexing='ij')
    def point(self,u,a):
        u,a=np.broadcast_arrays(u,a)
        wid,rad,mid=np.moveaxis(self.fn(u),-1,0)
        y=np.sin(a);z=np.cos(a)
        x=.5-u
        if self.skin==1:
            # Broad, blunt, slightly flattened rostrum, compressed tail stock
            rho=np.clip(1-u/.216,0,1)
            x+=.022*rho**2*(.57-z*z)
            z=np.sign(z)*np.abs(z)**(1.-.29*rho)
            y=np.sign(y)*np.abs(y)**(1.-.14*rho)
            ridge=np.exp(-((y-.091)/.055)**2)+.92*np.exp(-((y-.412)/.051)**2)+.88*np.exp(-((y-.684)/.048)**2)
            z*=1.+ridge*.057*np.clip((u-.25)/.15,.0,1.)
        if self.skin==2:
            x-=.007*np.clip(1.-u/.11,0,1)**2*np.cos(a*2.)
        if self.skin in [3,10]:
            # Lateral keel of the caudal peduncle
            z*=1.+np.exp(-((u-.757)/.07)**2-(y/.19)**2)*.64
        return np.stack([x,mid+rad*y,wid*z],axis=-1)
    def loft(self):
        v=self.point(self.u,self.a)
        uv=np.stack([self.u,self.a/TAU],axis=-1)
        color=marks(0,self.u,np.sin(self.a)*.5+.5)
        m.surface(v,color,False,st=uv,close=True)
        return self
    def side(self,u,latitude,sign=1):
        a=np.arcsin(np.clip(latitude,-1.,1.))
        if sign<0:a=pi-a
        return self.point(u,a)
    def gills(self,u1,u2,height=.65,n=5,span=.01,gap=.00143):
        theta=np.linspace(-1.,1.,21)
        for side in [-1,1]:
            for i,u in enumerate(np.linspace(u1,u2,n)):
                h=height*(1.-.19*i/(n-1))
                x=u-span*(1-theta**2)
                v=self.side(x,theta*h-.045,side)
                w=gap*(.15+np.sin(np.linspace(0,pi,len(theta)))**.53)
                stroke(v+Z*side*.00022,w,5,.34)
                stroke(v-X*gap*1.27,w*.59,8,.94,6)
    def jaw(self,begin,end,half=.66,dip=.05,r=.00156):
        # A curved ventral gape, with the corners wrapping toward the cheeks.
        t=np.linspace(-1,1,43)
        a=(1.5*pi+np.arcsin(t*half))
        u=begin+(end-begin)*t*t
        v=self.point(u,a)
        v[:,1]-=.0006
        w=r*((1.-np.abs(t)**3.)*.9+.18)
        stroke(v,w,9,.31,8)
        stroke(v-X*r*.81-Y*r*.38,w*.55,8,.81,7)
        if dip>0:
            for s in [-1,1]:
                v=self.side(np.linspace(end,end+.012,11),np.linspace(-np.sqrt(1-half**2),-np.sqrt(1-half**2)+dip,11),s)
                stroke(v+Z*.00036*s,r*.43,9,.51,7)
    def snout(self,u,span=.68,drop=.15):
        for s in [-1,1]:
            p=self.side(u,-np.sqrt(1-span**2),s)
            organ(5,p,[.004,.0027,.006],.49,rot(s*.41,X))
    def eyes(self,u,y,diameter,iris=.5):
        for s in [-1,1]:
            p=self.side(u,y,s)
            n=unit(s*Z+X*.24+Y*y)
            eye(p,n,diameter,iris)
    def mouth(self,gap=.0062,span=.071,sag=-.003,offset=.0):
        # The opening lives between the upper and lower body rings.
        a=np.linspace(.0,TAU,65)
        p=self.point(self.start,a)
        mid=p.copy()
        mid[:,1]=np.mean(p[:,1])+sag
        mid[:,2]*=.14
        mid[:,0]-=.019
        skin=np.stack([p,lerp(p,mid,.19),mid],axis=0)
        m.surface(skin,marks(9),close=True)
        stroke(p,.00231,8,.77)
        organ(9,[mid[:,0].mean(),mid[:,1].mean(),0],[.004,gap,span*.71],.42)
def shark_tail(at=.816,upper=.178,lower=.109,span=1.,shape=0):
    # The vertebral column points into the upper lobe. Row distribution
    # also captures the distinct subterminal notch near the upper tip.
    x=.5-at
    lead=.5-(at-.058)
    trail=-.386
    t=-.5
    sections=[
        (-1.,x-.097*span,x-.097*span-.002,-lower,0,.0004),
        (-.91,x-.079*span,x-.098*span,-lower*.911,0,.0017),
        (-.51,x-.019*span,x-.066*span,-lower*.47,0,.0061),
        (-.19,x+.019,x-.048,-lower*.186,0,.012),
        (.0,lead,trail,.0,0,.013),
        (.28,x+.002,-.407,upper*.27,0,.011),
        (.60,x-.055,-.451,upper*.61,0,.0076),
        (.73,x-.085,-.47,upper*.746,0,.0048),
        (.79,x-.102,-.46,upper*.778,0,.0031),
        (.914,-.468,-.49,upper*.912,0,.0022),
        (1.,-.499,-.501,upper,0,.00025)]
    if shape==1:
        for sub in [0,1,2,3]:
            ss=list(sections[sub]);ss[1]-=.048;ss[2]-=.048;sections[sub]=ss
    foil(sections,2,43,22)
def shark_fins(body,skin):
    whale=skin==1
    hammer=skin==2
    tiger=skin==4
    blue=skin==5
    white=skin==3
    # Large foils are true volumes, not two crossed paper triangles.
    top=.158 if whale else (.225 if hammer else (.173 if white else .161))
    if blue:top=.135
    if skin==6:top=.201
    origin=.464 if whale else (.258 if hammer else (.416 if blue else .318))
    x=.5-origin
    r=.199 if whale else (.128 if hammer else .162)
    edge=body.fn(origin)
    h=edge[2]+edge[1]*.72
    y2=.041 if not whale else .045
    sweep=.118 if hammer else (.139 if whale else .11)
    foil([(0.,x+r*.106,x-r*1.01,h*.68,0,.0142),(.19,x,x-r*.84,h+.018,0,.016),(.45,x-.018,x-r*.621,h+(top-h)*.47,0,.011),(.82,x-sweep*.68,x-sweep*.899,top-.018,0,.005),(1.,x-sweep*.928,x-sweep-.005,top-.0014,0,.00077)],1,23,18)
    for s in (-1,1):
        ux=.212 if whale else (.197 if hammer else .224)
        wd=body.fn(ux)[0]
        reach=.236 if whale else (.224 if blue else (.221 if white else .178))
        sweep=.221 if whale else (.222 if blue else .177)
        if skin==6:reach=.243
        x=.5-ux
        y=-.023 if not whale else -.036
        w=wd*.61
        foil([(0.,x+.012,x-.149,y,w*s,.013),(.24,x-.007,x-.13,y-.017,(w+.041)*s,.011),(.61,x-sweep*.34,x-sweep*.661,y-.038,reach*.70*s,.008),(.9,x-sweep*.724,x-sweep*.88,y-.051,reach*.94*s,.0037),(1.,x-sweep*.98,x-sweep-.005,y-.043,reach*s,.0004)],4,26,18,camber=s*.044)
        # Pelvics
        x=-.099 if whale else -.064
        y=-.045 if whale else -.043
        foil([(0.,x+.041,x-.066,y*.65,s*.012,.008),(.33,x+.013,x-.057,y,s*.035,.007),(.72,x-.017,x-.048,y-.016,s*.056,.004),(1.,x-.073,x-.075,y-.029,s*.074,.0004)],3,11,10)
    for s in [1,-1]:
        x=-.171 if s>0 else -.19
        h=(.024 if s<0 else .031)*s
        r=1.22 if whale or hammer else .87
        foil([(0.,x+.016,x-.072,h*.49,0.,.008),(.46,x-.008,x-.053,h*1.24,0.,.0047),(1.,x-.042,x-.047,h+s*.035*r,0.,.0004)],1 if s>0 else 3,12,12)
    shark_tail(upper=.212 if whale else (.15 if hammer else .182),lower=.162 if white else (.132 if whale else .096),shape=1 if white or skin==10 else 0)


SHARKS={
 1:('rhincodon_typus','Whale shark'),2:('sphyrna_mokarran','Great hammerhead'),
 3:('carcharodon_carcharias','Great white shark'),4:('galeocerdo_cuvier','Tiger shark'),
 5:('prionace_glauca','Blue shark'),6:('carcharhinus_longimanus','Oceanic whitetip shark'),
 7:('carcharhinus_melanopterus','Blacktip reef shark'),8:('negaprion_brevirostris','Lemon shark'),
 9:('carcharhinus_amblyrhynchos','Grey reef shark'),10:('isurus_oxyrinchus','Shortfin mako shark'),
 11:('triaenodon_obesus','Whitetip reef shark'),12:('stegostoma_tigrinum','Zebra shark'),
 13:('ginglymostoma_cirratum','Nurse shark')}
def make_shark(i):
    start()
    if i==1:
        body=Body([(0.,.072,.0095,-.015),(.015,.086,.026,-.013),(.043,.092,.041,-.007),(.111,.105,.063,-.004),(.19,.102,.079,.0),(.281,.093,.086,-.001),(.412,.072,.084,-.005),(.562,.052,.064,-.007),(.687,.031,.036,-.004),(.767,.021,.023,-.002),(.814,.014,.017,.0),(.862,.0019,.005,.027)],i,106,78).loft()
        body.mouth(.0085,.066,-.002)
        body.eyes(.028,.036,.00521,.37)
        body.gills(.128,.234,.734,span=.014,gap=.00208)
        body.snout(.009,.96)
        for sign in [-1,1]:
            for h in [.119,.433,.661]:
                u=np.linspace(.24,.785,49)
                v=body.side(u,h,sign)
                thick=.00208*np.sin(np.linspace(.034,3.11,len(u)))
                stroke(v,thick,0,.54+h*.49,7)
            p=body.side(.048,.17,sign)
            organ(5,p,[.0047,.0021,.0031])
    elif i==2:
        body=Body([(0.,.013,.006,.011),(.017,.033,.017,.006),(.046,.035,.026,.006),(.098,.043,.042,.002),(.193,.052,.061,.001),(.274,.055,.064,0.),(.42,.043,.059,-.002),(.56,.031,.045,-.001),(.716,.018,.027,.0),(.806,.014,.019,0),(.864,.001,.003,.026)],i).loft()
        for s in [-1,1]:
            # Broad cephalofoil, lobed leading edge & eyes on the ends.
            foil([(0.,.51,.431,.006,0.,.017),(.21,.511,.433,.008,.036*s,.018),(.39,.512,.463,.011,.066*s,.015),(.68,.511,.462,.01,.112*s,.013),(.8,.509,.453,.011,.136*s,.013),(.92,.503,.427,.012,.155*s,.016),(1.,.484,.442,.016,.165*s,.004)],0,31,26,bias=.014)
            eye([.48,.014,.162*s],[.22,.12,s],.0076,.28)
            organ(5,[.5008,.008,.142*s],[.0036,.0034,.007],.31)
        body.jaw(.081,.119,.93,.18,.0018)
        body.gills(.133,.211,.59,span=.0074)
    else:
        # Each multiplier is a proportion of a common shark body plan:
        # head breadth, body girth, snout length, relative axial compression.
        head,fat,tip,axial={
            3:(1.21,1.28,.92,1.),4:(1.51,1.21,.77,1.),5:(.77,.816,1.22,1.),
            6:(1.33,1.13,.86,1.),7:(.91,.92,1.,1.),8:(1.26,1.06,1.,1.),
            9:(.97,1.,1.02,1.),10:(.892,1.03,1.18,1.),11:(1.024,.917,.94,1.),
            12:(1.4,.89,.68,.79),13:(1.592,1.12,.66,.98)}[i]
        data=A([(0.,.002,.002,.006),(.014*tip,.019*head,.01,.007),(.043*tip,.036*head,.024,.008),(.094*tip,.043*head,.036,.006),(.174,.053,.055,.002),(.253,.061,.068,.0),(.355,.059,.069,.0),(.51,.041,.054,-.003),(.634,.029,.038,-.001),(.751,.016,.021,.002),(.814,.014,.017,.0),(.867,.002,.004,.028)])
        data[:,0]*=axial
        data[:,1]*=np.linspace(1.,fat,len(data))
        data[:,2]*=fat
        body=Body(data,i,92,58).loft()
        body.eyes(.084*tip*axial,.226,.00624 if i not in (5,10) else .00843,.18 if i==3 else .43)
        body.snout(.043*axial*tip,.78)
        body.jaw(.069*axial*tip,.144*axial*tip,.946,.19,.00257 if i==3 else .00199)
        body.gills(.147*axial,.222*axial,.63 if i!=3 else .74,span=.007,gap=.00198 if i==3 else .00112)
        if i in (12,13):
            for sign in [-1,1]:
                p=body.side(.024,-.69,sign)
                stroke([p,p-X*.003-Y*.013,p-X*.013-Y*.022],[.002,.0014,.00032],8,.59,7)
                if i==12:
                    for a in [.0,.65]:
                        u=np.linspace(.21,.588,24)
                        stroke(body.side(u,a,sign),.00233*np.sin(np.linspace(.023,pi-.02,len(u))),0,.5+a*.5,6)
    if i in (12,13):
        for side in [-1,1]:
            x=.323 if i==12 else .274
            foil([(0.,x+.019,x-.172,-.024,.03*side,.018),(.44,x-.002,x-.171,-.041,.083*side,.011),(.8,x-.054,x-.19,-.061,.124*side,.008),(1.,x-.144,x-.158,-.066,.14*side,.001)],4,21,14)
            foil([(0.,.03,-.09,-.018,side*.015,.009),(.61,.0,-.084,-.033,side*.046,.006),(1.,-.06,-.092,-.045,side*.062,.001)],3)
        for x in ([.169,.004] if i==12 else [.063,-.148]):
            y=body.fn(.5-x)[1]
            foil([(0.,x+.02,x-.138,y*.54,.0,.012),(.51,x-.01,x-.077,y+.025,.0,.008),(1.,x-.052,x-.072,y+.08,.0,.001)],1)
        base=.5-body.end+.08
        foil([(-1.,base-.064,base-.114,-.035,0,.001),(-.38,base+.014,base-.215,-.019,0,.006),(.0,base+.06,base-.254,.0,0,.011),(.36,base-.015,-.463,.031,0,.009),(.77,base-.121,-.478,.059,0,.005),(1.,-.481,-.501,.079,0,.001)],2,28,16)
    else:shark_fins(body,i)
    finish(*SHARKS[i],.34 if i==1 else .48,.72 if i==1 else .93,1.3 if i==1 else 1.12,False,i)

RAYS={16:('mobula_birostris','Giant oceanic manta ray'),17:('aetobatus_narinari','Spotted eagle ray'),18:('taeniura_lymma','Bluespotted ribbontail ray'),19:('mobula_alfredi','Reef manta ray')}
def make_ray(i):
    start()
    manta=i in [16,19]
    eagle=i==17
    tapered=i==18
    width={16:.795,17:.407,18:.24,19:.744}[i]
    if manta:
        spec=[(.0,.391,-.041,.104),(.096,.39,-.029,.084),(.14,.368,-.024,.066),(.195,.322,-.021,.042),(.356,.263,-.024,.031),(.588,.174,-.032,.025),(.81,.078,-.041,.017),(.96,.021,-.039,.008),(1.,-.011,-.015,.001)]
    elif eagle:
        spec=[(.0,.483,.101,.079),(.089,.474,.108,.072),(.19,.429,.107,.061),(.31,.377,.099,.036),(.67,.202,.035,.022),(.91,.104,-.017,.011),(1.,-.025,-.028,.0)]
    else:
        spec=[(.0,.49,.071,.049),(.187,.481,.069,.048),(.37,.453,.08,.038),(.734,.413,.107,.021),(.91,.351,.17,.012),(1.,.257,.253,.001)]
    z=np.linspace(-1.,1.,99)
    stations=PchipInterpolator(A(spec)[:,0],A(spec)[:,1:],axis=0)(abs(z))
    front,tail,h=stations.T
    theta=np.linspace(0,TAU,73)[None,:]
    c=np.cos(theta)
    s=np.sin(theta)
    x=(front+tail)[:,None]*.5+(front-tail)[:,None]*c*.5
    band=np.clip(1.-np.abs(z)[:,None]*5.,0.,1.)
    y=s*h[:,None]*(1.+c*.213)*.87
    if manta:
        y+=band*(.031*c+.018)+.02*abs(z[:,None])-.031*z[:,None]**2
        y-=band*.021*np.exp(-((x-.388)/.051)**2)
    else:y+=.018*abs(z[:,None])**1.61
    v=np.stack([x,y,z[:,None]*width+0.*y],axis=-1)
    tag=marks(0,(x-tail[:,None])/(front-tail)[:,None],np.broadcast_to(.5+.5*s,x.shape))
    uv=np.stack([x,z[:,None]+.0*y],axis=-1)
    m.surface(v,tag,False,st=uv,close=True)
    # Anterior ventral gills and eyes
    for sign in [-1,1]:
        if manta:
            p=A([.368,.026,sign*.104])
            organ(0,p,[.043,.034,.029],.71)
            eye(p+Z*sign*.023,[.21,.14,sign],.0116,.46)
            # Rolled cephalic lobes, with a visible inside surface
            sec=np.linspace(.0,1.,29)[:,None]
            t=np.linspace(-1.,1.,18)[None,:]
            rolled=(t*.83+.03)*pi*(.16+.71*sec)
            radius=.025+.017*np.sin(pi*sec)
            x=.339+.154*sec+.007*t
            y=-.013-.042*sec**2+radius*np.sin(rolled)+.019*t
            z=sign*(.114-.021*sec-radius*np.cos(rolled))
            mat=np.stack([x,y,z],axis=-1)
            m.surface(mat,marks(0,.82,np.clip(t*.95+.66+sec*0.,.0,1.)),sign<0)
            # Add a little thickness to the mouth corners
            stroke(mat[:,0],.0032,8,.64)
            stroke(mat[:,-1],.0029,8,.61)
        else:
            p=A([.379,.05 if eagle else .041,sign*.042])
            organ(0,p,[.033,.024,.019],.71)
            eye(p+Y*.014,[.28,.72,sign],.00971,.47)
            organ(5,p-X*.034+Y*.003,[.021,.013,.016],.46)
        for j in range(5):
            t=np.linspace(.0,1.,17)
            z=(.04+t*.061)*sign if manta else (.018+t*.029)*sign
            row=PchipInterpolator(A(spec)[:,0],A(spec)[:,1:])(abs(z)/width)
            x=.276-j*.029-.019*np.sin(pi*t) if manta else .345-j*.018-.011*np.sin(pi*t)
            t1=(2*x-row[:,0]-row[:,1])/(row[:,0]-row[:,1])
            y=-np.sqrt(np.clip(1.-t1*t1,.0,1.))*row[:,2]*(1.+t1*.213)*.87
            if manta:y+=np.clip(1.-np.abs(z/width)*5.,0.,1.)*(.031*t1+.018)+.02*abs(z/width)-.031*(z/width)**2
            else:y+=.018*abs(z/width)**1.61
            p=np.stack([x,y-.001,z],axis=-1)
            stroke(p,.00238*np.sin(np.linspace(.1,pi-.1,len(t))),5,.35,6)
    if manta:
        organ(9,[.389,.024,0],[.017,.025,.088],.51,mesh_res=34)
        for j in [-1,1]:
            z=np.linspace(-1.,1.,29)
            p=np.stack([.405-.019*z*z,.024+j*.023*np.sqrt(1.-z*z),z*.088],axis=-1)
            stroke(p,.004,8,.14)
    else:
        organ(9,[.42,-.035,0],[.016,.011,.042],.0)
    # Slender flexible tail; paired pelvic lobes
    x0=-.024 if manta else (.105 if eagle else .096)
    n=51
    u=np.linspace(0,1,n)
    path=np.stack([x0*(1-u)-.5*u,.001-.012*np.sin(4*u)+.014*u,np.sin(7*u)*.028*u],axis=-1)
    stroke(path,.0012+.017*np.exp(-u*12.)+.004*(1-u),0,.76,12)
    if not tapered:
        foil([(0.,x0+.086,x0-.067,.001,0,.015),(.51,x0+.048,x0-.041,.044,0,.008),(1.,x0-.018,x0-.028,.078,0,.001)],1)
    for sign in [-1,1]:
        foil([(0.,x0+.079,x0-.015,.001,sign*.014,.018),(.43,x0+.056,x0-.04,.003,sign*.04,.014),(1.,x0-.006,x0-.016,.0,sign*.084,.0001)],3)
    finish(*RAYS[i],.26 if manta else .48,.89,1.25,True,i)
def build():
    for i in SHARKS:make_shark(i)
    for i in RAYS:make_ray(i)
    path=SRC/'special.json'
    saved=json.loads(path.read_text(encoding='utf8')) if path.exists() else {}
    saved.update(special)
    json_file(path,saved)
if __name__=='__main__':build()

