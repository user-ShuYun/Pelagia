"""Morphometric templates for the reef guide. The body, gill cover, mouth,
orbit, iris, lateral spine, median fins, caudal rays, paired fins and hinges
are in the same physical frame as the other nectonic species."""
from sculpt import *
import nekton as bio
from nekton import marks,Body
from dataclasses import dataclass
@dataclass
class ReefRecord:
    id:int
    key:str
    cn:str
    sites:str
    activity:str
    size:float
    form:str
    multiplier:float
    note:str
    en:str
    def row(self):
        return f'{self.key} {self.cn} {self.sites} {self.activity} {self.size} {self.note}'
def catalog():
    a=[]
    for i,line in enumerate((SRC/'reef_catalog.txt').read_text(encoding='utf8').splitlines()):
        if not line or line[0]=='#':continue
        body,english=line.split('/')
        key,cn,sites,activity,size,form,mult,desc=body.split()
        a.append(ReefRecord(len(a)+1,key,cn,sites,activity,float(size),form,float(mult),desc,english))
    return a
# Half depth, width, mouth length, head elevation, caudal base, peduncle,
# tail half-span, fork depth, jaw drop, eye radius, eye latitude, dorsal crest.
plans={
 'tang':(.193,.073,.128,.91,.787,.169,.143,.041,-.026,.024,.42,.071),
 'sail':(.202,.066,.186,.87,.814,.166,.118,.014,-.034,.024,.41,.139),
 'naso':(.158,.071,.128,.91,.811,.172,.153,.083,-.018,.022,.52,.052),
 'butterfly':(.214,.066,.157,.86,.811,.152,.102,.011,-.046,.029,.37,.048),
 'chevron':(.173,.059,.144,.88,.81,.158,.121,.032,-.046,.024,.401,.057),
 'copper':(.199,.057,.251,.82,.838,.139,.102,.013,-.051,.027,.34,.056),
 'banner':(.197,.06,.141,.84,.827,.15,.123,.027,-.037,.026,.331,.069),
 'pygmy':(.197,.084,.126,.86,.792,.217,.12,-.028,-.009,.036,.411,.067),
 'angel':(.214,.08,.133,.89,.797,.201,.137,.006,-.008,.026,.397,.073),
 'queen':(.208,.074,.139,.893,.796,.188,.131,-.014,-.012,.025,.412,.069),
 'clown':(.176,.083,.124,.821,.789,.253,.115,-.03,-.001,.041,.478,.056),
 'maroon':(.17,.086,.141,.897,.793,.248,.127,-.019,-.021,.037,.428,.07),
 'damsel':(.182,.073,.113,.809,.775,.213,.127,.059,.013,.044,.446,.05),
 'chromis':(.151,.062,.128,.815,.735,.186,.15,.108,.011,.037,.462,.048),
 'wrasse':(.114,.057,.156,.83,.81,.329,.083,-.008,-.017,.023,.429,.037),
 'fairy':(.144,.061,.127,.77,.809,.293,.107,.012,.003,.033,.457,.055),
 'crescent':(.12,.071,.118,.901,.785,.264,.127,.081,-.01,.023,.473,.048),
 'bird':(.125,.057,.255,.831,.798,.282,.117,.034,-.054,.019,.521,.039),
 'hind':(.147,.09,.119,.798,.799,.315,.116,-.024,.029,.026,.498,.063),
 'trout':(.113,.083,.138,.781,.814,.305,.114,.025,.027,.023,.565,.048),
 'lyre':(.117,.075,.123,.786,.711,.291,.134,.131,.025,.022,.54,.05),
 'parrot':(.153,.093,.112,.867,.797,.277,.124,.041,-.024,.022,.508,.046),
 'hump':(.172,.118,.098,.982,.819,.262,.137,.031,-.051,.019,.368,.037),
 'cardinal':(.151,.069,.147,.711,.746,.198,.162,.099,.029,.051,.355,.104),
 'rabbit':(.182,.073,.169,.842,.806,.202,.128,.051,-.048,.024,.426,.061),
 'anthias':(.139,.059,.121,.759,.732,.218,.157,.137,.017,.029,.449,.047)}
def dimensions(row):
    h,w,muzzle,slope,L,ped,tail,fork,dip,eye,elev,crest=plans[row.form]
    i=row.id
    H=h*row.multiplier
    W=w*(1.+.082*math.cos(i*9.213))
    sn=muzzle*(1.+.083*math.sin(i*3.755))
    return H,W,sn,slope,L,ped*H,tail*row.multiplier,fork,dip,eye,elev,crest
def shape(r):
    H,W,sn,angle,L,ped,tail,fork,dip,eye,elev,crest=dimensions(r)
    f=r.form
    narrow=f in ['sail','butterfly','chevron','copper','banner','bird','rabbit']
    beak=f in ['hump','parrot']
    massive=f in ['trout','lyre','hind','hump']
    ratio=.213 if narrow else (.54 if massive or beak else .347)
    q=.024 if narrow else (.039 if massive else .028)
    u=sn*.55
    body=[[0.,q*.43,.005,dip],
        [sn*.12,q*.7,.014,dip+.001],
        [u,W*(.21 if narrow else .498),H*ratio,dip*.67],
        [sn,W*.671,H*.668*angle,dip*.26+.006],
        [sn+.083,W*.857,H*(angle+.033),.009],
        [.381,W,H,0.],
        [.465,W*.961,H*.987,-.002],
        [.549,W*.864,H*.911,-.0014],
        [.661,W*.534,H*.631,.0],
        [L-.021,ped*.761,ped*1.04,.0019],
        [L+.022,ped*.572,ped*.889,.0025]]
    if f in ['lyre','anthias','chromis','cardinal']:
        body[7][0]=.512;body[8][0]=.596
        body[8][1]=W*.566;body[8][2]=H*.594
        body[7][1]=W*.781;body[7][2]=H*.796
    if f=='copper' or f=='bird':
        body[2][2]=.018;body[2][1]=.014;body[2][3]=dip*.79
        body.insert(3,[sn*.76,.034,H*.266,dip*.59])
        body[4][1]=W*.674;body[4][2]=H*.629
    if f=='hump':
        body[2][2]=H*.57
        body[3][2]=H*.821;body[3][3]=H*.209
        body[4][2]=H*1.073;body[4][3]=H*.206
        body[5][2]=H*1.164;body[5][3]=H*.063
    if f=='naso':
        body[2][2]=H*.31;body[2][3]=-.002
        body[3][2]=H*.59;body[3][3]=H*.19
    if f=='banner':body[4][2]=H*.962
    return body
def orbit(r):
    h,w,sn,sl,L,ped,tail,fork,dip,eye,elev,crest=dimensions(r)
    p=sn+.018
    if r.form=='hump':p+=.041
    if r.form in ['cardinal','damsel']:p-=.002
    if r.form in ['hind','trout','lyre']:p+=.033
    return p,elev,eye
def cheeks(r,b):
    H,W,sn,sl,L,ped,tail,fork,dip,eye,elev,crest=dimensions(r)
    i=r.id;f=r.form
    beak=f in ['parrot','hump']
    wide=f in ['hind','trout','lyre','cardinal']
    tiny=f in ['sail','butterfly','chevron','copper','banner','bird','rabbit']
    eyeU,el,sz=orbit(r)
    jaw=.146 if wide else (.039 if tiny else .077)
    lip=.007 if beak else (.0053 if wide else .0032)
    bio.stroke(b.point(.0,np.linspace(.0,TAU,25)),lip,8,.56,6)
    bio.organ(9,[.503,dip,0.],[.0026,.004,.016 if not wide else .022],.27)
    for s in [-1,1]:
        eye=b.side(eyeU,el,s)
        n=unit(s*Z+Y*el*.461+X*.236)
        # The orbital ridge is continuous with the cheek. The dark pupil
        # sits slightly proud of the iris and receives separate highlights.
        a0,a1,_=orient(n)
        R=np.column_stack([a0,a1,n])
        bio.organ(0,eye-n*sz*.192,[sz*1.31,sz*1.21,sz*.631],.67,R,mesh_res=17)
        bio.organ(10,eye+n*sz*.067,[sz*1.022,sz,sz*.79],(.26 if i==86 else .58),R,mesh_res=21)
        bio.organ(6,eye+n*sz*.521,[sz*.702,sz*.69,sz*.442],.074,R,mesh_res=19)
        bio.organ(11,eye+n*sz*.935+X*sz*.17+Y*sz*.238,[sz*.081,sz*.072,sz*.052],.75,R,mesh_res=7)
        # Slender double fold of the operculum and secondary crescent.
        v=np.linspace(.0,1.,23)
        height=.51-1.23*v
        headend=eyeU+(.117 if not wide else .145)
        u=headend-.061*(v-.27)**2+.021*np.sin(v*pi)
        p=b.side(u,height,s)+Z*s*.0003
        rad=(.21+np.sin(pi*v)**.78)*(.00174 if not tiny else .00122)
        bio.stroke(p,rad,5,.227,5)
        bio.stroke(p+X*.0041,rad*.92,8,.6,5)
        if f in ['angel','queen','pygmy','maroon']:
            q=p[17]
            bio.stroke([q,q-X*.021+s*Z*.003,q-X*.064+s*Z*.009-Y*.023],[.005,.0041,.00043],7,.88,7)
        if f in ['tang','naso','sail']:
            n=2 if f=='naso' else 1
            for j in range(n):
                base=b.side(L-.045-.047*j,.0,s)
                bio.organ(7,base,[.036,.006,.006],.91,rot(.063*s,Y),mesh_res=10)
        # Protruding upper and lower jaw tips, lip seam, nasal apertures.
        m=np.linspace(0.,1.,16)
        length=jaw*m+.0001
        layer=b.fn(length)
        y=dip-.016*m-.007*np.sin(pi*m)
        p=b.side(length,(y-layer[:,2])/layer[:,1],s)+Z*s*.00051
        rad=lip*(.781-.672*m)
        bio.stroke(p,rad*.7,9,.3,6)
        bio.stroke(p-Y*rad[:,None]*1.23,rad*.66,8,.77,6)
        if beak:
            bio.organ(7,[.494,dip+.003,s*.005],[.013,.014,.013],.81,rot(-.31,Z),mesh_res=12)
        nostril=b.side(eyeU-sz*1.56,.257,s)
        bio.organ(5,nostril,[.0038,.0024,.0029],.117,R,mesh_res=7)
def finmesh(v,k,u,vv,pivot=(.0,.0,.0)):
    # u codes distance along the fin root, vv codes distance out along rays
    pivot=A(pivot)
    bio.m.surface(v,marks(k,vv,u,pivot[1]),st=np.stack([u,vv],axis=-1),w=pivot[[0,2]])
def median(r,b,s):
    H,W,sn,sl,L,ped,tail,fork,dip,eye,elev,crest=dimensions(r)
    f=r.form
    plumes=f in ['angel','pygmy','queen','sail','banner','butterfly','copper']
    wrasse=f in ['wrasse','crescent','fairy','bird','parrot','hump']
    wing=f in ['clown','maroon','anthias','hind','lyre','trout','cardinal','damsel','chromis']
    # Saw-edged anterior spines flow into a softer, rounded portion.
    start=sn+.097 if s>0 else (.318 if plumes else .428)
    if f=='banner':start=.184 if s>0 else .367
    if f=='sail':start=.248 if s>0 else .319
    if f=='cardinal':start=.216 if s>0 else .384
    end=L-(.061 if s>0 else .083)
    rays=31 if s>0 else 22
    if wing:rays=24 if s>0 else 14
    u,d=np.meshgrid(np.linspace(.0,1.,rays*3+1),np.linspace(.0,1.,7))
    t=start+(end-start)*u
    h=b.fn(t)
    foot=h[:,:,2]+s*h[:,:,1]*.926
    drift=np.sin(pi*u)
    depth=crest*(1.06 if s>0 else (.92 if plumes else .684))
    if wrasse:depth*=.84
    if f=='cardinal':depth*=1.05
    spread=depth*(.356+drift**.58*.86+.074*np.sin(TAU*u*rays+.5*pi))*(1.-.116*u)
    if wing and s>0:spread*=1.-.391*np.exp(-((u-.544)/.057)**2)
    if f=='cardinal' and s>0:
        spread*=.75+.432*np.sin(u*4*pi)
        spread*=1.-.909*np.exp(-((u-.451)/.091)**2)
        if r.id==85:spread+=.076*np.exp(-((u-.535)/.059)**2)
    if s>0 and r.id==97:spread+=.093*np.exp(-((u-.124)/.026)**2)
    if f=='sail':spread*=1.+.184*np.sin(pi*u)+.33*u
    sweep=(.027+(.084 if plumes else .066)*u+.041*drift)*d
    if plumes and f not in ['butterfly','copper','banner']:
        sweep+=.022*d*np.sin(pi*u)
    if f in ['angel','queen','pygmy','tang','sail','butterfly','copper']:
        spread+=.094*H+.208*H*u
        if f in ['angel','queen']:
            spread+=.026*u
            sweep+=d*(.033 if f=='angel' else .069)*u
    if f=='banner' and s>0:
        crest0=np.exp(-((u-.191)/.071)**2)
        spread+=crest0*.136
        sweep+=d**2*crest0*.191
    if f in ['banner','queen'] or r.id in (17,85):
        v=u-.22 if f=='banner' else u-.716
        plume=np.exp(-(v/.042)**2)
        if s>0 or (f=='queen' and s<0):
            sweep+=.173*d**2*plume
            spread+=.092*plume if f=='banner' else .031*plume
    if s<0 and f=='cardinal':spread*=1.05
    tip=foot+s*(spread+H*.088)
    if f in ['sail','angel','queen','tang','butterfly','copper','pygmy']:
        tip=tip*(1.-u**3*.59)+s*(H*.61+depth*.314)*u**3*.59
    tip=tip*(1.-u**17*.536)+foot*u**17*.536
    y=foot+(tip-foot)*d
    x=.5-t-sweep
    z=.0022*np.sin(u*TAU*rays)*d+.0056*d*d*np.cos(6.7*t)
    f0=np.stack([x,y,z],axis=-1)
    finmesh(f0,1,u,d)
    for j in range(1,(rays if s>0 else rays//2),2):
        line=f0[:,j*3,:]
        bio.stroke(line,np.linspace(.00211,.00066,len(line)),13,.771,4)
def caudal(r,b):
    H,W,sn,sl,L,ped,tail,fork,dip,eye,elev,crest=dimensions(r)
    f=r.form
    # A continuous lobed membrane is pinched at the end of each fin ray.
    n=23
    u,d=np.meshgrid(np.linspace(.0,1.,n*4+1),np.linspace(.0,1.,9))
    q=2.*u-1.;t=np.abs(q)
    round_tail=f in ['clown','maroon','pygmy','hind','wrasse','angel','queen','butterfly','chevron','copper','sail']
    if round_tail:
        extent=.981-.039*t**5-.061*(t-.31)**2-.021*t**26
        if fork>.0:extent-=fork*(1.-t)**1.6
        else:extent+=.019*(1.-t)**1.4
    else:
        extent=.992-fork*(1.-t**1.57)-t**26*.017
    if f in ['anthias','lyre','crescent','naso']:
        extent=.988-fork*(1.-t**2.49)-t**31*.014
    if f=='cardinal' and r.id==85:extent+=.026*np.cos(q*TAU*4.5)
    extent+=.0021*np.sin(u*TAU*n)
    length=(L-.037)*(1.-d)+extent*d
    y=ped*q*.806*(1.-d)+tail*q*(.89+.11*np.abs(q))*d+.0025
    z=(.0016*np.cos(u*n*TAU)-.0012*np.cos(q*5.))*d
    v=np.stack([.5-length,y,z],axis=-1)
    finmesh(v,2,u,d)
    for j in range(n+1):bio.stroke(v[:,j*4,:],np.linspace(.00187,.00073,len(v)),13,.713,4)
def paired(r,b,s):
    H,W,sn,sl,L,ped,tail,fork,dip,eye,elev,crest=dimensions(r)
    base_u=orbit(r)[0]+.169
    f=r.form
    # A folded fan connects to a weighted hinge, distinct from the body wave.
    for k in [4,3]:
        if k==3 and f in ('trigger','lyretrigger','cow','trunk','puffer','toby'):continue
        length=.179 if k==4 else .119
        if k==4 and f in ('toby','puffer','cow','trunk'):length=.117
        if k==4 and f in ('jack','pompano'):length=.296
        if k==3 and f=='bat':length=.161
        if f in ['hind','tang','queen','wrasse','naso','angel','pygmy']:length*=1.12
        if k==3 and f in ['anthias','cardinal','maroon','banner']:length*=1.24
        base=b.side(base_u+.028*(k==3),-.169 if k==4 else -.869,s)
        u,d=np.meshgrid(np.linspace(.0,1.,32),np.linspace(.0,1.,8))
        t=2.*u-1.
        if k==4:
            x=base[0]-length*d*(1.-.349*t*t+.094*t-.071*np.cos(pi*t*1.41))
            y=base[1]+t*(.024+.043*d)+d*(.024 if f in ['tang','naso','wrasse','crescent'] else -.026)
            z=base[2]+s*d*(.027+.034*np.sin(pi*d)+.011*t)-s*.006*(1.-d)
        else:
            x=base[0]-length*d*(.981-.224*t*t)+.0235*t
            y=base[1]-(.0245+.065*d-.027*t*d)*d+.006
            z=base[2]+s*d*.021
        v=np.stack([x,y,z],axis=-1)
        finmesh(v,k,u,d,base)
def generate(r):
    bio.start()
    b=Body(shape(r),n=57,k=32).loft()
    cheeks(r,b)
    for s in [1,-1]:
        median(r,b,s)
        paired(r,b,s)
    caudal(r,b)
    # Project a continuous authored skin over the whole painted silhouette.
    # Iris and soft fin accents use their own shader groups.
    for j,v in enumerate(bio.m.nodes):
        bio.m.st[j]=np.stack([.5-v[:,0],.5-v[:,1]],axis=-1)
    bio.m.finish('f_garden_'+r.key,weighted=True)
def manifest(records):
    detail={}
    for r in records:
        h,w,sn,sl,L,ped,tail,fork,dip,eye,elev,crest=dimensions(r)
        detail[r.key]=dict(english=r.en,frequency=1.35+min(1.7,.278/r.size),amp=.629 if r.form in ['wrasse','anthias','crescent','fairy'] else .476,wave=1.054,flat=False,skin=50,model='garden_'+r.key)
    json_file(SRC/'reef_models.json',detail)
    (SRC/'reef_survey.txt').write_text('\n'.join(r.row() for r in records)+'\n',encoding='utf8')
if __name__=='__main__':
    items=catalog();selected=items
    if sys.argv[1:]:selected=[r for r in items if str(r.id) in sys.argv[1:]]
    for row in selected:generate(row)
    manifest(items)
