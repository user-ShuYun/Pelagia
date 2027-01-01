"""Second fish collection. Body profiles, median fin insertions,
articulated jaws, armour, spines, fin threads and paired barbels."""
import reef_forms as rf
from reef_forms import *
newplans={
'trigger':(.201,.081,.184,.816,.838,.199,.138,.032,-.026,.028,.697,.075),
'lyretrigger':(.179,.074,.167,.861,.761,.191,.184,.144,-.017,.025,.663,.084),
'puffer':(.153,.128,.112,.931,.828,.214,.101,-.021,.006,.036,.377,.072),
'toby':(.148,.092,.164,.917,.817,.218,.108,-.019,-.031,.041,.553,.066),
'trunk':(.197,.155,.141,.927,.791,.177,.107,-.021,-.051,.038,.58,.061),
'cow':(.178,.127,.126,.886,.756,.181,.123,-.008,-.038,.041,.661,.073),
'goat':(.108,.065,.151,.802,.769,.253,.134,.095,-.044,.028,.413,.058),
'snapper':(.144,.069,.137,.857,.798,.265,.136,.054,.004,.031,.454,.069),
'soldier':(.147,.071,.121,.871,.798,.256,.129,.087,.012,.056,.32,.076),
'squirrel':(.111,.065,.128,.788,.811,.223,.121,.079,.014,.044,.427,.062),
'jack':(.121,.056,.109,.874,.754,.186,.165,.136,.012,.024,.368,.068),
'pompano':(.221,.057,.101,.959,.733,.133,.148,.118,.003,.025,.231,.115),
'scad':(.079,.041,.096,.804,.778,.274,.123,.117,.001,.027,.35,.041),
'goby':(.094,.052,.089,.825,.793,.421,.079,-.017,.003,.031,.678,.062),
'sleeper':(.092,.056,.108,.768,.802,.414,.089,-.013,-.007,.026,.679,.059),
'coral_goby':(.162,.094,.097,.919,.785,.315,.127,-.023,.03,.047,.575,.049),
'dart':(.075,.043,.109,.789,.834,.391,.093,.017,.013,.021,.397,.042),
'bat':(.267,.072,.127,.964,.836,.232,.116,.016,-.031,.029,.283,.159),
'spade':(.238,.081,.113,.944,.791,.209,.136,.053,-.024,.028,.276,.114),
'lip':(.167,.085,.147,.931,.784,.269,.163,.044,-.013,.028,.382,.059),
'grunt':(.159,.071,.132,.802,.793,.254,.134,.076,-.011,.031,.389,.059)}
rf.plans.update(newplans)
def library():
    out=[]
    for line in (SRC/'shelf.txt').read_text('utf8').splitlines():
        if not line.strip() or line.startswith('#'):continue
        tags,en=line.split('/')
        key,cn,sites,mode,size,form,h,note=tags.split()
        out.append(ReefRecord(301+len(out),key,cn,sites,mode,float(size),form,float(h),note,en))
    return out
box=['cow','trunk']
small=['goby','sleeper','coral_goby','dart']
armour=box+['puffer','toby']
bill=['trigger','lyretrigger']
silver=['jack','pompano','scad']
def silhouette(r):
    f=r.form
    h,w,s,sl,L,ped,tail,fork,dip,eye,elev,crest=dimensions(r)
    points=shape(r)
    if f in bill:
        points[2][2]=h*.26;points[2][3]=-.023
        points[3][2]=h*.669;points[3][3]=-.013
        points[4][2]=h*.876;points[4][3]=.0
        points[5][3]=-.018
        points[6][3]=-.014
    if f in armour:
        points[2][1]=w*.581;points[2][2]=h*.499
        points[3][2]=h*.77;points[3][1]=w*.79
        points[4][2]=h*1.012;points[4][3]=-.008
        points[6][2]=h*.942;points[6][3]=-.018
        points[7][2]=h*.797;points[8][2]=h*.438
        points[5][3]=points[6][3]=-.027
        if f in box:
            points[4][2]=h*.916
            points[5][2]=h*.997
            points[6][2]=h*.991
            points[7][2]=h*.887
            points[7][1]=w*.899
            points[8][1]=w*.466
    if f in ('puffer','trunk','cow'):
        points[2][3]=dip*.54
        points[4][1]=w*.922
        points[6][1]=w*.994
        points[5][2]=h*1.063
    if f in ('snapper','grunt','jack','pompano'):
        points[2][1]=w*.614
        points[2][2]=h*.488
        points[3][2]=h*.704
        points[3][3]=.0038
    if f in ('lip','grunt'):
        points[2][2]=h*.544
        points[3][2]=h*.769
    if f in silver:
        points[5][0]=.31;points[5][3]=.005
        points[6][0]=.421;points[6][2]=.904*h
        points[7][0]=.495;points[7][2]=.748*h
        points[8][0]=.641;points[8][2]=.336*h
        if f=='pompano':
            points[3][2]=h*.556;points[3][3]=h*.137
            points[4][2]=h*.917;points[4][3]=h*.139
    if f in ('bat','spade'):
        points[2][2]=h*.37;points[2][3]=h*.01
        points[3][3]=h*.077;points[4][3]=h*.079
        points[8][2]=h*.71;points[7][2]=h*.926
    if f in small+['soldier','squirrel','lip']:
        points[2][2]=h*.623;points[2][1]=w*.61
        points[3][2]=h*.789
        points[2][3]=-.003
        if f in small:
            points[4][2]=h*.956
            points[5][2]=h*.914
            points[7][2]=h*.798
            points[8][2]=h*.672
    if f=='goat':
        points[3][2]=h*.607;points[3][3]=-.013
        points[4][2]=h*.862
    return points
class Coffer(Body):
    def point(self,u,a):
        p=super().point(u,a)
        u,a=np.broadcast_arrays(u,a)
        mask=np.clip((u-.05)/.137,0.,1.)*np.clip((.721-u)/.14,0.,1.)
        w,h,offset=np.moveaxis(self.fn(u),-1,0)
        z=np.cos(a);y=np.sin(a)
        p[...,2]=np.sign(z)*abs(z)**(1.-.584*mask)*w*(1.-.284*y*mask)
        p[...,1]=np.sign(y)*abs(y)**(1.-.462*mask)*h+offset
        return p

def fins(r,b,sg):
    h,w,sn,sl,L,ped,tail,fork,dip,eye,elev,crest=dimensions(r)
    f=r.form
    top=sg==1
    a=sn+.086 if top else .422
    end=L-.068
    if f in bill:a=.449 if top else .488;end=L-.048
    if f in armour:a=.568 if top else .611;end=L-.075
    if f in silver:a=.306 if top else .409;end=L-.03
    if f=='goat':a=.272 if top else .566;end=L-.086
    if f in ('bat','spade'):a=.221 if top else .319;end=L-.062
    if f=='dart':a=.205 if top else .403;end=.792
    if f=='squirrel':a=.232 if top else .471
    count=29 if top else 18
    if f in armour:count=12
    if f in bill:count=22
    u,t=np.meshgrid(np.linspace(0.,1.,count*3+1),np.linspace(0.,1.,9))
    along=a+(end-a)*u
    dims=b.fn(along)
    root=dims[...,2]+sg*dims[...,1]*.954
    e=np.maximum(.0,np.sin(pi*u))**.67
    extent=crest*(.38+.72*e)
    sweep=.064+.049*u+.012*e
    if f in bill:
        extent=crest*(.66+.63*e+.244*np.cos(u*pi))
        sweep=.032+.046*e+.011*u
    if f in armour:
        extent=crest*(.16+.91*e+.41*(1.-u))
        sweep=.063+.042*e
    if f in ('soldier','squirrel','lip','grunt','snapper') and top:
        extent=crest*(.197+.961*e+.39*np.cos(pi*u)-.43*np.exp(-((u-.512)/.088)**2)+.52*np.exp(-((u-.803)/.198)**2))
    if f=='goat' and top:
        extent=crest*(.35+.81*e+.56*np.cos(pi*u))
        extent*=1.-.99*np.exp(-((u-.519)/.187)**4)
        sweep=.047+.025*e
    if f in silver:
        loc=.245 if top else .131
        lobe=np.exp(-((u-loc)/.136)**2)
        extent=crest*(.211+.98*lobe+.221*e)
        if f=='pompano':extent+=lobe*.049
        sweep=.017+.121*lobe+.033*e
    if f in small:
        extent=crest*(.411+.741*e)
        if top:
            extent*=1.-.85*np.exp(-((u-.39)/.049)**2)
            extent+=np.exp(-((u-.146)/.118)**2)*(.067 if r.id in (369,370) else .022)
            if r.id in (377,379,380):extent+=.198*np.exp(-((u-.094)/.045)**2)
    if f in ('bat','spade'):
        span=(.172 if f=='bat' else .109)*(.744 if not top else 1.)
        central=.504 if f=='bat' else .37
        plume=np.exp(-((u-central)/.259)**2)
        extent=.074*e+span*plume+.009
        if r.id==385:extent+=.096*plume+.015
        sweep=.016+.159*plume+.071*e
    if not top and f in ['snapper','grunt','lip','goby','sleeper','squirrel']:extent*=.617
    extent=np.maximum(.0,extent)*(.847+.143*e+.094*np.cos(u*TAU*count))
    extent+=.027*h
    tip=root+sg*extent
    tx=.5-along-t*sweep
    ty=root*(1.-t)+tip*t
    tz=.0014*t*np.sin(u*TAU*count)+.0037*t*t*np.sin(11.*along)
    v=np.stack([tx,ty,tz],axis=-1)
    finmesh(v,1,u,t)
    for i in range(1,count,2):
        rib=v[:,3*i]
        if f=='goat' and top and .37<i/count<.68:continue
        bio.stroke(rib,np.linspace(.00148,.00042,len(rib)),13,.69,4)
    if r.id in [362,363]:
        for j in range(3):
            q=v[-1,(23 if top else 8)+2*j]
            t=np.linspace(0,1,25)
            y=.086*sg*np.sin(pi*t)
            path=q-t[:,None]*X*(.391-.045*j)+(y*Y[1])[:,None]*Y+.021*np.sin(t*5.)[:,None]*Z
            bio.stroke(path,.00062+.0014*(1.-t),13,.8,5)

def markers(r,b):
    f=r.form
    H,W,sn,_,L,ped,_,_,dip,*_=dimensions(r)
    if f in bill:
        base=.296
        p=b.side(base,.892)
        p[2]=.0
        p[1]+=.002
        q=p-X*.048+Y*.129
        bio.stroke([p,q],[.0089,.0007],7,.81)
        bio.stroke([p-X*.019,q-X*.014-Y*.061],[.0051,.0011],7,.71)
        bio.stroke([p-X*.047,p-X*.088+Y*.059],[.0052,.001],7,.51)
        for j in [-1,1]:
            bio.organ(7,[.504,dip-.0001,j*.0048],[.007,.0058,.0041],.74)
    for o in [-1,1]:
        if f=='cow':
            p=b.side(sn+.009,.774,o)
            length=.134 if r.id==324 else .072
            bio.stroke([p,p+X*length+Y*length*.87+Z*.046*o],[.025,.00091],13,.61,12)
            p=b.side(.552,-.764,o)
            bio.stroke([p,p-X*length*1.32-Y*.047+Z*.042*o],[.032,.002],13,.61,12)
        if f=='goat':
            t=np.linspace(0.,1.,24)
            length=.201+.033*math.sin(r.id)
            p=b.side(.081,-.933,o)
            path=p-X*(length*t**1.371)[:,None]-Y*(.144*np.sin(t*1.34))[:,None]+Z*o*t[:,None]*.051+X*.024*t[:,None]*o
            bio.stroke(path,.00051+.005*(1.-t)**1.19,7,.91,8)
        if f=='squirrel':
            p=b.side(.27,.0,o)
            bio.stroke([p,p-X*(.074 if r.id==354 else .041)+Z*o*.009-Y*.038],[.0061,.00031],7,.61)
        if f=='lip':
            for j in [-1,1]:
                bio.organ(8,[.491,dip+j*.008,.009*o],[.0131,.012,.019],.72,mesh_res=15)
        if f in silver:
            for u in np.arange(.554,L-.04,.011):
                bio.organ(13,b.side(u,.06,o),[.0072,.0082,.0017],.79,mesh_res=7)
        if r.id==384:
            path=np.stack([[-.409,.046*o,.0],[-.487,.1*o,.0],[-.578,.118*o,.02]])
            bio.stroke(path,[.0041,.00189,.0005],13,.9)
def make(r):
    bio.start()
    type0=Coffer if r.form in box else Body
    b=type0(silhouette(r),n=62,k=36).loft()
    cheeks(r,b)
    for sg in [1,-1]:
        fins(r,b,sg)
        paired(r,b,sg)
    caudal(r,b)
    markers(r,b)
    for i,v in enumerate(bio.m.nodes):
        bio.m.st[i]=np.stack([.5-v[:,0],.5-v[:,1]],axis=-1)
    bio.m.finish('f_shelf_'+r.key,weighted=True)
def manifest_shelf(items):
    forms={}
    for r in items:
        freq=1.14+min(1.87,.261/r.size)
        amp=.246 if r.form in box else (.327 if r.form in armour+bill else .518)
        if r.form in small:amp=.639
        forms[r.key]=dict(english=r.en,frequency=freq,amp=amp,wave=1.082,flat=False,skin=50,model='shelf_'+r.key)
    json_file(SRC/'shelf_models.json',forms)
    (SRC/'shelf_survey.txt').write_text('\n'.join(r.row() for r in items)+'\n',encoding='utf8')
if __name__=='__main__':
    items=library()
    for row in items:
        if len(sys.argv)>1 and str(row.id) not in sys.argv[1:]:continue
        make(row)
    manifest_shelf(items)
    print('Prepared',len(items),'new models')

