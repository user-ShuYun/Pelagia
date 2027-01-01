"""Build the playable field guide, a swimming clearance raster and school routes."""
from meshlib import *
from land import Field,R,PPM
from scipy.ndimage import maximum_filter,gaussian_filter
from collections import Counter
import random
F=Field()
rng=np.random.default_rng(997130)
random.seed(3571)
rr=random.uniform;choose=random.choice
stations={
    'A':(0,0,29),'B':(-66,-31,24),'C':(66,-5,25),'D':(-47,65,24),'E':(-121,35,31),
    'F':(-18,-115,39),'G':(103,-91,31),'H':(111,108,29),'I':(109,55,24)}
def read_ip(f):return struct.unpack('<I',f.read(4))[0]
def clear():
    upper=F.h.copy()
    with (ASSETS/'ocean/colonies.pdat').open('rb') as f:
        keys=[f.read(read_ip(f)).decode('utf8') for i in range(read_ip(f))]
        bounds={}
        for k in keys:
            b=(STAGE/(k+'.pm')).read_bytes()
            p=np.frombuffer(b,dtype='f4',offset=16,count=struct.unpack_from('<I',b)[0]*3).reshape(-1,3)
            bounds[k]=(p.max(0),p.min(0))
        for i in range(read_ip(f)):
            cx,cz,idx,tier,n=struct.unpack('<4iI',f.read(20))
            ar=np.frombuffer(f.read(n*64),dtype='f4').reshape(n,16)
            k=keys[idx]
            if k in ('r_arch','r_coast_land_rocks_02') or k.startswith('c_grass'):continue
            hi,lo=bounds[k]
            x,y,z=ar[:,3],ar[:,7],ar[:,11]
            extent=np.linalg.norm(ar[:,[0,4,8]],axis=1)
            radius=max((hi[0]-lo[0]),(hi[2]-lo[2]))*.42*extent
            top=y+hi[1]*ar[:,5]
            ix=np.round((x+R)*PPM).astype('i4');iz=np.round((z+R)*PPM).astype('i4')
            np.maximum.at(upper,(iz,ix),top)
            for row in np.flatnonzero(radius>.33):
                a,b=ix[row],iz[row]
                r=max(.1,radius[row]*PPM);rad=math.ceil(r)
                dz,dx=np.mgrid[-rad:rad+1,-rad:rad+1]
                f2=(dx*dx+dz*dz)/(r*r)
                h=np.where(f2<=1,top[row]-f2*.37*r/PPM,-1000)
                block=upper[b-rad:b+rad+1,a-rad:a+rad+1]
                if h.shape==block.shape:np.maximum(block,h,out=block)
    # Also rasterize the deck and bridge in the shoal clearance atlas.
    wreck=ASSETS/'ocean/farstar.json'
    if wreck.exists():
        from scipy.spatial.transform import Rotation
        info=json.loads(wreck.read_text())
        mat=Rotation.from_euler('YXZ',np.array(info['heel'])[[1,0,2]]).as_matrix()
        for part in info['boxes']:
            x,y,z,w,h,d=part
            if y>6:continue
            u,v=np.meshgrid(np.linspace(x-w,x+w,int(w*9)+2),np.linspace(z-d,z+d,int(d*9)+2))
            pts=np.stack([u,y+h+u*0,v],axis=-1).reshape(-1,3)@mat.T+info['origin']
            idx=np.round((pts+R)*PPM).astype('i4')
            np.maximum.at(upper,(idx[:,2],idx[:,0]),pts[:,1])
    vents=ASSETS/'ocean/vents.json'
    if vents.exists():
        info=json.loads(vents.read_text())
        for part in info['shells']:
            x,y,z=A0=np.array(part[:3])+info['base']
            r,h=part[3:]
            a,b=round((x+R)*PPM),round((z+R)*PPM)
            rng0=math.ceil(r*PPM+.4)
            dz,dx=np.mgrid[-rng0:rng0+1,-rng0:rng0+1]
            mask=(dz*dz+dx*dx)<=(r*PPM+.4)**2
            ij=(b+dz[mask],a+dx[mask])
            upper[ij]=np.maximum(upper[ij],y+h)
    ceil=maximum_filter(upper,3)
    ceil=np.maximum(upper,gaussian_filter(ceil,.91))
    ceil=np.minimum(-.64,ceil).astype('f4')
    (ASSETS/'ocean/swim.pdat').write_bytes(ceil.tobytes())
    return ceil
def table():
    premade=json.loads((SRC/'prepared_fish.json').read_text(encoding='utf8'))
    extra_file=SRC/'special.json'
    if extra_file.is_file():premade.update(json.loads(extra_file.read_text(encoding='utf8')))
    addition=SRC/'reef_models.json'
    more=[]
    if addition.exists():
        premade.update(json.loads(addition.read_text(encoding='utf8')))
        more=(SRC/'reef_survey.txt').read_text(encoding='utf8').splitlines()
    if (SRC/'mantle_models.json').exists():
        premade.update(json.loads((SRC/'mantle_models.json').read_text(encoding='utf8')))
        more+=(SRC/'mantle_survey.txt').read_text(encoding='utf8').splitlines()
    if (SRC/'shelf_models.json').exists():
        premade.update(json.loads((SRC/'shelf_models.json').read_text(encoding='utf8')))
        more+=(SRC/'shelf_survey.txt').read_text(encoding='utf8').splitlines()
    jp=json.loads((SRC/'nachat/kit/manifest.json').read_text(encoding='utf8'))['items']
    jp['suzuki']=jp['seabass']
    hf={a['id']:a for a in [json.loads(s) for s in (SRC/'fish/world.jsonl').read_text(encoding='utf8').splitlines()]}
    rows=[]
    for s in (SRC/'survey.txt').read_text(encoding='utf8').splitlines()+more:
        if not s.strip() or s.startswith('#'):continue
        key,name,places,style,length,note=s.split(maxsplit=5)
        entry=premade[key]
        english=jp[key]['name']['en'] if key in jp else (hf[key]['common'] if key in hf else entry['english'])
        length=float(length)
        if key=='lophius_piscatorius':entry['flat']=True
        if style=='giant':entry['frequency']=.37 if length>6. else .52
        if style=='ray':entry['frequency']=.31
        if style=='ribbon':entry['frequency']=.54
        if key.startswith('mobula'):entry['amp']=.88
        lum={'myctophum_punctatum':.72,'malacosteus_niger':.67,'argyropelecus_aculeatus':.53,'himantolophus_groenlandicus':.58,'macropinna_microstoma':.43}.get(key,0)
        row=dict(key=key,name=name,en=english,sites=places,style=style,length=length,note=note,freq=entry['frequency'],amplitude=entry['amp'],wave=entry['wave'],flat=entry['flat'],light=lum,skin=entry.get('skin',0),model=entry.get('model',key))
        if 'pattern' in entry:row.update(pattern=entry['pattern'])
        if row['skin']>=50:row['en']=entry['english']
        rows.append(row)
    assert len(set(v['name'] for v in rows))==len(set(v['key'] for v in rows))==len(rows)
    return {v['key']:v for v in rows}
def routes(rows,ceil):
    from shelf_routes import distribute
    school_bank={k:v for k,v in rows.items() if v['model'].startswith('shelf_')}
    rows={k:v for k,v in rows.items() if k not in school_bank}
    groups=[]
    # size, radius, mean speed, centre altitude over local bottom
    traits={
       'home':(3,.67,.155,.58),'hover':(2,1.8,.21,1.15),'upright':(2,.64,.088,.49),
       'reef':(7,3.42,.48,1.65),'pair':(3,2.2,.33,1.34),'solo':(1,5.42,.62,2.25),
       'cloud':(26,2.35,.36,1.26),'school':(13,5.8,.84,2.66),'shoal':(58,8.2,1.46,3.21),
       'hunter':(2,10.8,1.66,4.08),'giant':(1,17.2,1.92,5.6),'flat':(2,2.2,.27,.18),
       'benthic':(2,1.71,.22,.24),'surface':(14,6.22,.82,6.1),'eel':(1,1.6,.32,.77),
       'ribbon':(1,5.4,.4,3.2),'garden':(17,.1,.01,.17),'ray':(1,12.5,1.05,4.3),
       'cetacean':(1,22.3,2.1,7.8),'turtle':(1,6.9,.51,2.5),'drift':(5,3.2,.17,3.9),
       'squid':(5,5.5,.66,1.7),'octopus':(1,1.95,.23,.45)}
    def add(key,zone,n,x,y,z,radius,speed,phase,ratio=.68,az=0.,spread=1.,size=1.,flow=1,show=0):
        if key not in rows:return
        groups.append(dict(k=key,zone=zone,count=n,at=[round(x,3),round(y,3),round(z,3)],r=round(radius,3),v=round(speed,3),angle=round(phase,4),ratio=round(ratio,3),az=round(az,3),spread=round(spread,3),size=round(size,3),flow=flow,show=show))
    # Independently staged invertebrates. The largest animal enters from
    # an upper corner of the fault before turning across the water column.
    add('architeuthis_dux','I',1,100.3,-44.9,74.1,22.3,1.09,-1.356,.82,.086,1.,1.,1,1)
    add('magnapinna','H',1,119.8,-134.6,114.9,3.71,.244,-2.71,.611,.02,1.,1.,-1,1)
    add('grimpoteuthis','H',2,112.1,-139.2,119.96,.82,.186,1.9,.671,.09,.86,1.,1,1)
    add('dosidicus_gigas','I',5,116.7,-37.6,66.,6.1,1.071,-1.77,.617,-.066,.74,1.,1,1)
    add('watasenia_scintillans','I',31,108.3,-41.93,66.26,1.16,.188,1.26,.791,.091,1.61,1.,-1,1)
    add('enteroctopus_dofleini','E',1,-119.16,-16.7,32.6,2.12,.218,1.79,.661,.28,1.,1.,1,1)
    add('amphioctopus_marginatus','B',1,-67.3,-7.686,-30.5,.86,.152,1.75,.686,.134,1.,1.,-1,1)
    # The entry lagoon. Keep the principal path open down the middle.
    add('mobula_birostris','A',1,.85,-2.52,6.1,12.0,1.22,-1.37,.94,.0,show=1)
    add('nanyouhagi','A',5,-1.55,-5.71,2.04,2.27,.45,1.34,.84,-.04,1.06,1.09,-1,1)
    add('kiirohagi','A',6,1.03,-5.83,2.50,2.45,.57,1.29,.93,.06,1.21,1.06,1,1)
    add('tatejima','A',2,1.5,-5.46,.35,2.9,.37,.99,.56,.24,1.2,1.03,1,1)
    add('kakurekumanomi','A',4,-2.41,-6.55,3.85,.48,.147,1.21,.70,-.32,.86,1.12,1,1)
    add('akanehanagoi','A',28,-4.96,-4.54,.44,2.41,.42,.40,.8,.19,1.16,1.,1,1)
    add('akanehanagoi','A',33,5.52,-4.43,-.33,2.58,.49,2.33,.62,-.4,1.32,1.02,1,1)
    add('debasuzume','A',42,2.65,-3.57,-5.81,3.26,.49,2.04,.86,-.6,1.4,1.,-1,1)
    add('lutjanus_kasmira','A',22,1.49,-3.63,-7.53,5.98,.98,.97,.60,.14,1.17,1.,-1,1)
    add('fueyakko','A',2,-4.,-5.3,1.05,2.13,.33,1.05,.73,.21,1.02,1.12,-1,1)
    add('zanclus_cornutus','A',3,-4.34,-4.04,-3.26,3.5,.45,1.14,.77,.03,1.0,1.,1,1)
    add('rurisuzume','A',23,2.96,-6.22,-2.,1.65,.4,2.6,.8,-.22,1.0,1.0,-1,1)
    add('tsubameuo','A',7,-2.,-3.39,-12.6,6.,.76,2.6,.55,.2,1.1,1.,-1)
    add('napoleon','A',1,-6.,-4.57,-7.,5.4,.64,2.,.6,.0,1.,1.,1)
    add('chinanago','B',23,-67.1,-6.05,-30.8,.3,.02,.1)
    add('nishikianago','B',19,-64.9,-6.0,-30.1,.3,.02,.1)
    add('rhincodon_typus','F',1,-17.,-9.1,-97.6,25.,1.62,-1.43,.73,0.,1.,1.,1,1)
    add('sphyrna_mokarran','G',4,99.,-7.42,-93.,11.3,1.81,.55,.82,.12,.96,.89,1,1)
    add('regalecus_glesne','I',1,111.,-42.3,56.2,7.41,.56,1.63,.75,.1,1.,1.,1,1)
    add('stygiomedusa_gigantea','H',1,115.18,-136.01,113.,2.41,.159,1.71,.81,.2,1.,1.1,1,1)
    add('tiburonia_granrojo','H',2,106.3,-139.16,113.,1.6,.19,1.45,.65,.3,1.44,1.09,1,1)
    add('atolla_wyvillei','H',8,112.72,-138.21,115.54,1.6,.22,-1.16,.7,.1,2.64,1.12,1,1)
    add('atolla_wyvillei','I',12,106.,-41.61,65.,2.1,.18,.67,.68,0.,2.1,1.18,1,1)
    add('aurelia_aurita','I',8,113.,-40.81,63.9,1.5,.17,1.31,.82,.14,1.83,1.09,1,1)
    # Repeat a species at additional biomes without inflating the guide.
    for key,row in rows.items():
        style=row['style']
        n,r,v,a=traits[style]
        size=row['length']
        for zone in row['sites']:
            if zone not in stations:continue
            if any(q['k']==key and q['zone']==zone for q in groups):continue
            px,pz,width=stations[zone]
            if key.startswith('mobula') and zone=='C':
                add(key,zone,1,65,-4.36,1.3,8.,1.17,1.66,.85,.3,1.,.87,-1);continue
            if zone=='A':width=25
            n1=max(1,round(n*rr(.55,1.33)))
            if size>=1 and n1>1:n1=round(max(1,n1*.7))
            if style in ('turtle','ray','giant','cetacean'):n1=1
            for trial in range(26):
                theta=rr(-math.pi,math.pi);distance=width*rr(.08,.87)
                x=px+math.cos(theta)*distance
                z=pz+math.sin(theta)*distance
                if zone=='A' and distance<10.:continue
                if zone=='D' and abs(x+47)<7.2 and abs(z-65)<17.5:continue
                if zone=='I':x=rr(96,124);z=rr(50,67)
                bottom=float(F.floor(x,z))
                high=float(F.sample(x,z,ceil))
                if high>-2.7 or high>-.6*size-.95:continue
                if zone=='I' and high>-43.:continue
                if style in ['flat','home','benthic'] and high>bottom+1.21:continue
                break
            height=high+a*rr(.8,1.36)
            if zone=='D' and style not in ['home','benthic','flat','eel']:height+=rr(.7,5.6)
            if zone in 'FG' and style!='flat':height=rr(-13.3,-2.4)
            if zone=='H' and style not in ['home','benthic']:height=high+rr(2.3,14.5)
            if zone=='I' and style not in ['flat','benthic']:height=rr(-50.8,-33.6)
            if style=='surface':height=rr(-1.92,-.74)
            if style=='ray' and zone!='H':height=-4.6
            height=min(-max(1.1,.46*size),max(height,high+.42))
            add(key,zone,n1,x,height,z,r*rr(.73,1.22),v*rr(.86,1.18),rr(-math.pi,math.pi),rr(.57,.91),rr(-math.pi,math.pi),rr(.82,1.21),rr(.88,1.06),choose([-1,1]))
    # Migration routes between the eight reefs and the descent.
    for i in range(420):
        x=rr(-193,193);z=rr(-193,193);high=float(F.sample(x,z,ceil))
        if min(math.hypot(x-px,z-pz)/width for px,pz,width in stations.values())<.82:continue
        if high>-3.5:continue
        zone='A' if high>-14. else ('E' if x<-84 else ('F' if high>-57. else 'I'))
        key=choose([k for k,row in rows.items() if zone in row['sites'] and row['style'] in ('hunter','solo','reef','school','shoal','pair')])
        style=rows[key]['style']
        n,r,v,a=traits[style]
        height=min(-1.59,high+rr(.63,1.28)*a)
        if zone=='F' and rand()<.73:height=rr(-18.,-3.)
        add(key,'*',max(1,round(n*rr(.74,1.7))),x,height,z,r,v,rr(-math.pi,math.pi),rr(.60,.97),rr(-math.pi,math.pi),1.,rr(.87,1.12),choose([-1,1]))
    from bluewater import outer_routes
    outer_routes(add,rows,groups,traits)
    distribute(groups,school_bank,ceil,F,stations,traits)
    return groups
rand=random.random
if __name__=='__main__':
    rows=table()
    from bluewater import setup
    setup(rows)
    ceil=clear()
    groups=routes(rows,ceil)
    json_file(ASSETS/'species.json',list(rows.values()))
    (ASSETS/'ocean'/'routes.json').write_text(json.dumps(groups,separators=(',',':')),encoding='utf8')
    print('Species / groups / individuals',len(rows),len(groups),sum(g['count'] for g in groups))
    print('Reachable',len(set(v['k'] for v in groups if v['zone']!='*')))
    print('Missing',set(rows.keys())-set(v['k'] for v in groups))

