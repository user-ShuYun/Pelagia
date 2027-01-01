"""Odontocete and rorqual surfaces sharing the longitudinal fluke rig."""
from nekton import *
import nekton as N
ANIMALS={
    20:("megaptera_novaeangliae","Humpback whale"),
    21:("orcinus_orca","Orca"),
    22:("tursiops_truncatus","Common bottlenose dolphin"),
    23:("delphinus_delphis","Short-beaked common dolphin"),
    24:("stenella_attenuata","Pantropical spotted dolphin"),
    25:("balaenoptera_musculus","Blue whale"),
    26:("lagenorhynchus_obliquidens","Pacific white-sided dolphin")
}
def flat_color(s,uv,v):
    return .5+.5*np.sin(uv_grid(*v.shape[:2])[...,0]*TAU)*s
def flukes(i):
    size={20:.171,21:.169,25:.144}.get(i,.132)
    for s in [-1,1]:
        foil([(0.,-.346,-.439,.0,.0,.011),(.211,-.364,-.47,.001,size*.213*s,.014),(.53,-.398,-.462,.017,size*.568*s,.012),(.791,-.431,-.469,.025,size*.81*s,.0083),(.94,-.464,-.489,.027,size*.967*s,.004),(1.,-.496,-.502,.021,size*s,.0005)],2,27,20,encoding=lambda u,v:flat_color(s,u,v))
def forelimbs(i,body):
    whale=i in [20,25]
    for s in [-1,1]:
        if i==20:
            t=np.linspace(0,1,37)
            # The leading edge of each long pectoral is scalloped.
            reach=.323
            chord=.078*np.sin((t*.81+.18)*pi)**.71
            a=.218-.184*t+.004*np.sin(t*TAU*11)+.024*np.sin(pi*t)
            y=-.031-.103*t-.016*np.sin(pi*t)
            z=(.055+t*(reach-.055))*s
            arm=np.column_stack([t,a,a-chord,y,z,.002+.14*chord])
            foil(arm,4,45,20,encoding=lambda u,v:flat_color(s,u,v))
            for j in range(4,36,3):
                p=arm[j]
                # Individual bumps are grown on the moving flipper mesh.
                center=A([p[1]-.004,p[3],p[4]])
                organ(4,center,[.007,.007,.006],.54,pivot=arm[0,[1,3,4]])
        else:
            x0=.218 if whale else (.265 if i==21 else .251)
            reach=.125 if whale else (.17 if i==21 else .148)
            span=.166 if whale else (.21 if i==21 else .151)
            axis=body.fn(.5-x0)
            y=-axis[1]*.38
            z=axis[0]*.53*s
            w=1.26 if i==21 else (.77 if whale else .91)
            foil([(0.,x0+.028,x0-w*.122,y,z,.022),(.29,x0+.016,x0-w*.112,y-.032,z*.7+reach*.26*s,.017),(.62,x0-.021,x0-w*.124,y-.076,reach*.73*s,.014),(.88,x0-span*.52,x0-span*.88,y-.107,reach*.96*s,.007),(1.,x0-span*.81,x0-span,y-.114,reach*s,.0015)],4,23,19,encoding=lambda u,v:flat_color(s,u,v))
def blowhole(body,at,whale=False):
    y=body.fn(at)
    pos=A([.5-at,y[1]+y[2],0.])
    for d in ([-1,1] if whale else [0]):
        wd=.003 if whale else .006
        organ(5,pos+Z*d*.006,[.008,.00121,wd],.34,rot(d*-.31,Y))
def humpback(i):
    body=Body([(0.,.006,.004,-.014),(.012,.033,.019,-.012),(.055,.061,.039,-.015),(.143,.081,.063,-.01),(.204,.092,.083,.001),(.315,.094,.093,.0),(.438,.089,.094,-.006),(.534,.076,.087,-.006),(.692,.054,.073,-.008),(.786,.036,.057,-.014),(.891,.021,.031,-.011),(.942,.014,.012,.0)],i,103,65).loft()
    blowhole(body,.204,True)
    for s in [-1,1]:
        u=np.linspace(.0,.213,47)
        lat=.33-.47*(u/.213)**1.41
        p=body.side(u,lat,s)
        stroke(p+.00021*Z*s,.00246,9,res=8)
        stroke(p+.00039*Z*s-.00309*Y,.00218,8,.43)
        eye(body.side(.208,-.132,s),[.038,-.092,s],.00418,.34)
        if i==20:
            for v in [.0,.43,.83]:
                for d in np.linspace(.019,.136,8):
                    p=body.side(d,.93-v*.55,s)
                    if v==.0:p=body.side(d,.998,s)
                    organ(0,p,rr(.002,.0041),.77,mesh_res=7)
            for j in range(6):
                c=body.side(.07+rr(-.06,.04),-.32+rr(-.23,.09),s)
                organ(12,c,rr(.0012,.0032),.74,mesh_res=6)
        # Longitudinal ventral grooves
        for a in np.linspace(-.991,-.33,17):
            u=np.linspace(.021,.57,41)
            y=-1.+(1.+a)*(1.-.73*(u/.59)**1.3)
            p=body.side(u,y,s)
            stroke(p,.00084*np.sin(np.linspace(.0,pi,len(u)))+.00016,12,.26,5)
    x=-.17 if i==20 else -.248
    h=body.fn(.5-x)
    y=h[1]+h[2]
    if i==20:foil([(0.,x+.067,x-.086,y-.032,.0,.017),(.31,x+.042,x-.043,y+.009,.0,.012),(.69,x-.004,x-.031,y+.017,.0,.008),(1.,x-.044,x-.055,y+.038,.0,.001)],1)
    else:foil([(0.,x+.021,x-.077,y-.022,.0,.011),(.47,x+.014,x-.039,y+.009,.0,.007),(1.,x-.032,x-.041,y+.032,.0,.001)],1)
    forelimbs(i,body)
def delphinid(i):
    orca=i==21
    if orca:
        station=[(.0,.009,.007,-.013),(.009,.024,.015,-.009),(.046,.054,.048,.003),(.107,.069,.069,.013),(.213,.083,.097,.017),(.323,.087,.103,.016),(.456,.074,.091,.017),(.624,.054,.071,.016),(.756,.039,.055,.012),(.891,.019,.028,.006),(.948,.009,.009,.0)]
    else:
        station=[(0.,.005,.005,-.006),(.009,.013,.009,-.005),(.029,.017,.011,-.005),(.071,.022,.015,-.002),(.094,.028,.024,.004),(.125,.041,.043,.015),(.182,.053,.06,.022),(.294,.063,.075,.018),(.433,.061,.077,.012),(.554,.049,.068,.008),(.727,.032,.048,.0),(.88,.017,.027,-.002),(.952,.008,.006,0)]
        if i==22:
            for j in range(1,7):
                q=list(station[j]);q[1]*=1.07;q[2]*=1.08;station[j]=q
        if i==26:
            for j in range(1,6):
                q=list(station[j]);q[0]*=.73;q[1]*=1.03;station[j]=q
    body=Body(station,i,94,58).loft()
    blowhole(body,.181,False)
    forelimbs(i,body)
    for s in [-1,1]:
        eye(body.side(.139 if orca else .16,-.11,s),[.144,-.0,s],.00693 if orca else .00677,.36)
        u=np.linspace(.0,.132 if orca else .138,37)
        lat=-.039-.29*(u/u.max())**1.12+.077*np.sin(pi*(u/u.max())**2)
        p=body.side(u,lat,s)
        stroke(p,.0018 if orca else .0011,9,.17,8)
        if orca:stroke(p-Y*.0032,.0029,8,.16)
        else:
            # The forehead bulges above a separate narrow beak.
            organ(0,[.399,.031,s*.004],[.031,.027,.025],.77)
    if orca:
        foil([(0.,.115,-.098,.072,.0,.029),(.34,.073,-.044,.157,.0,.024),(.65,.019,-.042,.231,.0,.012),(.87,-.018,-.051,.281,.0,.008),(1.,-.043,-.058,.304,0.,.001)],1,31,22)
    else:
        foil([(0.,.112,-.097,.061,0.,.018),(.31,.069,-.024,.101,0.,.012),(.62,.028,-.023,.144,0.,.009),(.88,-.012,-.042,.166,0.,.005),(1.,-.043,-.058,.174,0.,.001)],1,22,16)
def build():
    for i,name in ANIMALS.items():
        start()
        if i in [20,25]:humpback(i)
        else:delphinid(i)
        flukes(i)
        finish(*name,.217 if i in [20,25] else (.37 if i==21 else .576),.724 if i in [20,25] else .957,1.52,False,i)
def save():
    pre=SRC/'special.json'
    saved=json.loads(pre.read_text(encoding='utf8')) if pre.exists() else {}
    saved.update(N.special)
    json_file(pre,saved)
if __name__=='__main__':build();save()

