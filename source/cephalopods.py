"""Mobile benthic and pelagic cephalopods. Mantle-first squid and
head-first cuttlefish use opposite orientations. Local parametric frames
carry paired suckers along each independently animated arm."""
from sculpt import *
from scipy.interpolate import CubicSpline
catalog=[
('enteroctopus_dofleini','北太平洋巨型章鱼','Giant Pacific octopus','E',2.13,'腕足粗壮，红褐色皮肤上突起的细小肉瘤让轮廓变得模糊。'),
('octopus_cyanea','日章鱼','Day octopus','CQ',.84,'在亮暗交错的珊瑚间仔细找，它的皮肤上有一片片深浅变化的斑纹。'),
('octopus_vulgaris','普通章鱼','Common octopus','DR',.96,'观察八条腕各自卷曲的方式，朝下的一面分布着浅色吸盘。'),
('hapalochlaena_lunulata','大蓝环章鱼','Greater blue-ringed octopus','M',.179,'小小的身体布满亮蓝圆环，用长焦从远处观察它的斑纹。'),
('amphioctopus_marginatus','椰子章鱼','Coconut octopus','B',.276,'暗色的腕足边缘有明亮的浅线，背部散布着像细网一样的斑纹。'),
('wunderpus_photogenicus','奇妙蛸','Wunderpus octopus','BQ',.341,'铜褐色长腕上布满白色环带，眼睛上方有一对长长的突起。'),
('thaumoctopus_mimicus','拟态章鱼','Mimic octopus','M',.514,'斑马般的长腕各自伸展，头部的白色斑块在沙地上很显眼。'),
('grimpoteuthis','小飞象章鱼','Dumbo octopus','HO',.335,'靠近头顶的一对鳍像大耳朵，腕与腕之间连着柔软的膜。'),
('architeuthis_dux','大王乌贼','Giant squid','I',9.34,'头部有一对大眼。八条短腕之外，还拖着两根末端加宽的长触腕。'),
('dosidicus_gigas','美洲大赤鱿','Humboldt squid','I',1.46,'两片三角形的鳍贴在外套膜末端，身体会在红褐色和浅色之间闪动。'),
('sepioteuthis_lessoniana','莱氏拟乌贼','Bigfin reef squid','CR',.474,'宽而薄的鳍几乎绕过整个外套膜，游动时边缘像波浪一样起伏。'),
('watasenia_scintillans','萤火鱿','Firefly squid','IL',.086,'躯干和腕端带有浅蓝色的发光点。关掉探灯，等一小群游到眼前。'),
('doryteuthis_opalescens','加州枪乌贼','Market squid','E',.263,'修长的外套膜泛着粉色珠光，透明感很强的侧鳍随游动收放。'),
('sepioteuthis_sepioidea','加勒比礁鱿','Caribbean reef squid','M',.271,'身侧伸出浅蓝色的宽鳍，背部的浅色斑点随着摆动时隐时现。'),
('magnapinna','大鳍鱿','Bigfin squid','H',4.72,'两片大鳍缓慢扇动，细长的丝状附肢在拐角之后几乎垂直向下。'),
('vampyroteuthis_infernalis','幽灵蛸','Vampire squid','O',.316,'深红色的膜把腕连成一件披风，身体两旁伸出两片小鳍。'),
('sepia_officinalis','欧洲乌贼','Common cuttlefish','DR',.417,'身体宽扁，瞳孔弯曲，背面会浮现一排深浅不一的条纹。'),
('sepia_apama','澳洲巨型乌贼','Giant cuttlefish','EN',.873,'厚重的外套膜边缘绕着一圈波浪状的鳍，背部能看见活动的深色斑纹。'),
('metasepia_pfefferi','火焰乌贼','Flamboyant cuttlefish','Q',.144,'深色、浅色和亮黄斑块交错，腕尖透着紫红色。'),
('sepia_latimanus','宽腕乌贼','Broadclub cuttlefish','CN',.536,'从上方观察它的斑驳背部，活动时宽长的鳍边会荡起连续的波纹。')]
def tag(k=0,t=.0,i=0.,q=.0):
    t,i,q=np.broadcast_arrays(t,i,q)
    return np.stack([t*0+k/16.,t,i/12.,q],axis=-1)
def sphere0(p,r,k=0,steps=24,R=None,q=.0):
    m.ellipsoid(A(p),A(r),tag(k,q=q),steps,steps//2,R)
def tube(path,r,k=0,w=9,i=0,parameters=None,cap=False):
    if parameters is None:parameters=np.linspace(0.,1.,len(path))
    t=np.repeat(parameters[:,None],w+1,axis=1)
    m.tube(path,r,tag(k,t,i),w,cap)
def lens(p,axis,r,kind,slit=True):
    a,b,n=orient(axis)
    R=np.column_stack([a,b,n])
    sphere0(p-n*.31*r,[r*1.33,r*1.27,r*.86],0,22,R)
    sphere0(p,[r*1.06,r,r*.83],5,22,R)
    if slit:
        t=np.linspace(-.78,.78,27)
        y=.091*np.cos(t*7.8)-.071 if kind>=16 else t*t*.18-.05
        z=.84*np.sqrt(1.-(t/1.05)**2-y*y)
        path=p+r*(np.column_stack([t,y,z])@R.T)
        tube(path,(.14+.04*np.cos(6.*t))*r*np.clip(1.07-t**4*2.91,.17,1.),6,7)
    else:sphere0(p+n*r*.594,[r*.814,r*.804,r*.379],6,23,R)
    sphere0(p+n*r*.816-a*r*.31+Y*r*.31,r*.091,7,9)
def cups(path,r,i,kind,lower,amount=14):
    # Along each lane a short frustum opens into a shallow recessed cup.
    t=np.linspace(0.,1.,len(path))
    axis=unit(np.gradient(path,axis=0))
    width=unit(np.cross(axis,lower))
    h=unit(np.cross(width,axis))
    for j in range(amount):
        j0=round(lerp(.162,.894,(j+.34)/amount)*(len(path)-1))
        radius=r[j0]
        if radius<.0015:continue
        for s in [-1,1]:
            a=unit(h[j0]+s*width[j0]*.453)
            p=path[j0]+a*radius*.857+axis[j0]*radius*s*.094
            u=unit(np.cross(a,axis[j0]));v=unit(np.cross(a,u))
            phi=np.linspace(0,TAU,8)
            tangent=u*np.cos(phi)[:,None]+v*np.sin(phi)[:,None]
            cup=p+radius*(np.array([0.,.262,.423,.401,.268])[:,None,None]*a+tangent[None,:,:]*np.array([.341,.376,.433,.286,.036])[:,None,None])
            tone=np.array([.48,.91,1.,.71,.166])[:,None]+phi[None,:]*.0
            m.surface(cup,tag(2,t[j0],i,tone),close=True)
def skin_web(paths,stop,kind):
    for j in range(len(paths)):
        v,U=np.mgrid[0.:1.:complex(0,stop),0.:1.:7j]
        a=paths[j][:stop];b=paths[(j+1)%len(paths)][:stop]
        S=lerp(a[:,None,:],b[:,None,:],U[...,None])
        S+=Y*(np.sin(U*pi)*v*.033)[...,None]
        frac=v*((stop-1.)/(len(paths[j])-1.))
        m.surface(S,tag(8,frac,(j+U)%len(paths),U))
def octopus(k):
    # Arms radiate around the crown, with curled tapering tips. Species
    # differ in mantle proportions, spread, webbing and sucker visibility.
    slim=k in [5,6]
    ear=k in [7,15]
    span=[.457,.478,.449,.423,.38,.489,.512,.221][k if k<8 else 7]
    thick=[.039,.031,.034,.036,.041,.017,.022,.024][k if k<8 else 7]
    size=.71 if slim else (.997 if ear else 1.)
    head=Y*(.044 if not ear else .03)
    sphere0(head,A([.109,.096,.109])*size,0,38)
    direction=-.23 if not ear else .0
    base=head+Y*(.116 if not ear else .18)-X*(.053 if not ear else .01)
    mantle=A([.119,.161,.117])*size
    if ear:mantle=A([.159,.211,.149])
    sphere0(base,mantle,0,39,rot(-direction,Z))
    for s in [-1,1]:
        pt=head+(X*.047+Y*.048+Z*.078*s)*size
        axis=unit(X*.416+Z*s+Y*.29)
        rr0=.033 if not slim else .022
        if ear:rr0=.041
        lens(pt,axis,rr0,k,not ear)
        if ear:
            q=base+Y*.051+Z*s*.114
            u,v=np.meshgrid(np.linspace(0.,1.,31),np.linspace(.0,1.,14))
            x=(u-.5)*(.119+.132*v)-.067*v
            y=(.011+.074*np.sin(pi*u))*v+.029*v
            z=(.046+.123*np.sin(pi*u)**.58)*v*s
            m.surface(q+np.stack([x,y,z],axis=-1),tag(3,v,s+1,u))
        elif slim:
            q=pt+Y*.023
            tube([q,q+Y*.047+X*.012,q+Y*.081-X*.006],[.019,.009,.001],0,9)
        else:
            for q in range(3):
                root=pt+Y*.02-X*q*.012
                tube([root,root+Y*.021,root+Y*.052-X*.002],[.013,.007,.001],0,7)
    funnel=head+X*.092*size-Y*.021
    tube([funnel-X*.021,funnel+X*.018,funnel+X*.048-Y*.011],[.021,.024,.013],9,13)
    sphere0(funnel+X*.047-Y*.011,[.003,.011,.011],6,10)
    for j in range(78 if not slim and not ear else 16):
        phi=rr(0.,TAU);a=rr(-.61,1.42)
        d=unit(A([math.cos(a)*math.sin(phi),math.sin(a),math.cos(a)*math.cos(phi)]))
        p=base+rot(-direction,Z)@(mantle*d)
        rad=rr(.0035,.011)
        sphere0(p,[rad,rad*.88,rad],0,7)
    paths=[]
    for j in range(8):
        angle=j*TAU/8.+.21
        t=np.linspace(.0,1.,53)
        spread=span*rr(.71,1.08)
        if j==7 or j==3:spread=span*1.06
        curl=rr(.32,.84)
        lean=.095*np.sin(t*7.25+j*2.)
        theta=angle+lean+.33*(t-.41)*math.cos(j*1.73)
        radius=.047+spread*(t*.994+.061*np.sin(pi*t))
        if not ear:
            radius-=np.maximum(t-.708,.0)**2*curl*1.81
            y=.012-.149*t-.042*np.sin(pi*t)+.058*t*t*np.cos(7.*t+j)+.018*math.sin(j*1.72)
            y+=smooth(t,.697,.999)*.097*math.sin(j*3.82)
        else:
            radius=.047+spread*t
            y=.016-.361*t+.037*np.sin(t*5.+j)
        x=np.cos(theta)*radius
        z=np.sin(theta)*radius
        path=np.stack([x,y,z],axis=-1)
        paths.append(path)
        r=thick*(1.-.949*t**1.127)*(1.+.087*np.sin(TAU*3.*t+j))+.001
        tube(path,r,1,10,j,cap=True)
        if not ear:cups(path,r,j,k,-Y,14 if not slim else 11)
    skin_web(paths,(37 if k==7 else 43) if ear else (11 if slim else 18),k)
def smooth(x,a,b):
    t=np.clip((x-a)/(b-a),.0,1.)
    return t*t*(3.-2.*t)
def squid(k):
    cut=k>=16
    reef=k in [10,13] or cut
    giant=k==8
    bigfin=k==14
    mainAxis=-X if cut else X
    if bigfin:mainAxis=Y
    up=Y if not bigfin else -X
    width=[.05,.071,.087,.062,.054,.089,.026,.087,.136,.149,.162,.147][k-8]
    reach=.419 if cut else (.344 if giant else .503)
    end=.474
    if bigfin:reach=.159
    # Tapered pressure mantle with a visibly flared, rolled leading edge.
    length=np.linspace(0.,1.,48)
    taper=PchipInterpolator([0.,.052,.16,.43,.63,.83,.988,1.],[1.,.929,.977,1.,.921,.714 if reef else .601,.143,.028])(length)
    mantle=mainAxis*(end-reach)+(mainAxis*reach)*length[:,None]
    ct=end-reach
    u,t=np.meshgrid(np.linspace(.0,1.,39),length)
    if cut:
        x=(ct+t*reach)
        y=np.cos(u*TAU)*taper[:,None]*width*.53+.041
        z=np.sin(u*TAU)*taper[:,None]*width
        m.surface(np.stack([-x,y,z],axis=-1),tag(0,t,0,u),close=True)
    else:
        v=mantle[:,None,:]+(up*np.cos(u*TAU)[...,None]+Z*np.sin(u*TAU)[...,None])*width*taper[:,None,None]
        m.surface(v,tag(0,t,0,u),close=True)
    ring=mainAxis*ct+(Y*.041 if cut else 0.)
    head=ring-mainAxis*.678*width-up*width*.166
    if not cut:
        sphere0(head,width*A([.928,.789,.815]),0,31)
        m.torus(ring,mainAxis,width,.00238,tag(0),44,7)
    else:
        sphere0(head,[.128,.098,.122],0,36)
        head=ring-mainAxis*.684*width
        m.torus(ring,mainAxis,width*.726,.004,tag(9),42,7,1.23)
    for s in [-1,1]:
        # Rhomboid fins on pelagic squid, a travelling skirt on reef squid
        # and cuttlefish. Long thread arms distinguish deep bigfin squid.
        start=.058 if reef else (.497 if not giant else .63)
        t,u=np.meshgrid(np.linspace(start,1.,57),np.linspace(0.,1.,12))
        h=(t-start)/(1.-start)
        section=np.interp(t,length,taper)*width
        breadth=width*(.614 if reef else 1.094)
        if bigfin:breadth=width*2.436
        span=breadth*(np.sin(pi*h)**.438 if reef else 1.-np.abs(2.*h-1.)**.816)
        side=s*(section*.811+span*u)
        point=mainAxis+up*.0
        v=mainAxis*(ct+t*reach)[...,None]+Z*side[...,None]+up*(.014*np.sin(4.45*h+1.02)*u+.08*section)[...,None]
        if cut:v+=Y*.034
        m.surface(v,tag(3,u,1+s,h))
        q=head-mainAxis*.19*width+s*Z*(.691*width)+up*.139*width
        axis=unit(s*Z*.916-mainAxis*.376+up*.114)
        eye_size=.338*width
        if giant:eye_size=.021
        if cut:eye_size=.037
        lens(q,axis,eye_size,k,cut)
        for j in range(3):
            c=q+up*eye_size*.64+mainAxis*(j-1)*eye_size*.41
            if cut:tube([c,c+Y*.034,c+Y*.052+X*.016],[.018,.012,.001],0,7)
    n=10
    for j in range(n):
        # Eight muscular arms and two slender, club-ended feeding tentacles.
        club=j in [3,8]
        ang=TAU*j/n+.27
        axis=Z*math.cos(ang)+up*math.sin(ang)
        across=unit(np.cross(mainAxis,axis))
        t=np.linspace(0.,1.,66 if club else 44)
        phase=j*1.33
        root=head-mainAxis*width*.44+axis*width*.326
        aim=.493 if club else rr(.266,.374)
        if cut:aim=.47 if club else rr(.354,.436)
        if giant:aim=.511 if club else rr(.064,.137)
        span=aim+root.dot(mainAxis)
        bend=np.sin(t*3.41+phase)*t
        spread=width*((.413-.316*t)*np.sin(t*pi)+.233*bend+.411*t*t)
        curl=.0167*t*np.cos(t*8.+phase)
        drop=.018*t*t
        if cut:
            spread=width*.31*t+.034*np.sin(t*5.4+phase)*t
            drop=.077*t+.041*bend
        if giant and club:
            spread=t*.106+np.sin(t*TAU)*.034
            drop=t*t*.136
        if bigfin:
            spread=.084*smooth(t,.0,.172)+.021*t+.014*np.sin(9.*t+phase)*t
            drop=.0
            axial=span*(smooth(t,.0,.095)*.052+smooth(t,.16,1.)*.923)
        else:axial=span*t
        path=root-mainAxis*axial[:,None]+axis*spread[:,None]+across*curl[:,None]-up*np.asarray(drop)[...,None]
        radius=width*(.167 if not cut else .152)*(1.-.941*t**1.24)+.00039
        if club and not bigfin:
            radius=width*(.084+.149*np.exp(-((t-.941)/.057)**2))*smooth(t,1.027,.957)
        if bigfin:radius=width*(.111-.064*smooth(t,.06,.261))*(1.-.46*t)
        tube(path,radius,1,10,j,cap=True)
        if not bigfin and not club:cups(path,radius,j,k,-axis,12)
        if club and not bigfin:
            for slot in range(11):
                f=len(path)-11+slot
                m.ellipsoid(path[f]-axis*radius[f]*.96,radius[f]*.48,tag(2,t[f],j,.88),7,4)
    if not bigfin:
        c=ring-up*width*.76
        tip=c-mainAxis*.836*width-up*width*.318
        tube([c,tip],[width*.258,width*.128],9,10)
        sphere0(tip,width*.104,6,10)
def build():
    global m
    data={};notes=[]
    for idx,(key,cn,en,places,size,note) in enumerate(catalog):
        random.seed(4998+idx)
        m=Form()
        if idx<=7 or idx==15:octopus(idx)
        else:squid(idx)
        model="mantle_"+key
        m.finish('f_'+model,lod=True)
        octo=idx<7 or idx>=16
        style='octopus' if octo else 'squid'
        data[key]=dict(model=model,english=en,frequency=.512,amp=.42,wave=1.01,flat=octo,skin=60+idx)
        notes.append(f'{key} {cn} {places} {style} {size} {note}')
    json_file(SRC/'mantle_models.json',data)
    (SRC/'mantle_survey.txt').write_text('\n'.join(notes)+'\n',encoding='utf8')
if __name__=='__main__':build()
