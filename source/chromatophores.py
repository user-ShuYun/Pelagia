"""Generate continuous bilateral species-specific skin maps, including
scales, pigment boundaries, head masks, eyespots and contrasting fin edges."""
import os
os.environ['OPENBLAS_NUM_THREADS']='1'
from reef_forms import *
from PIL import Image
from scipy.ndimage import zoom, gaussian_filter
from concurrent.futures import ProcessPoolExecutor
import re
sn=np.sin;cs=np.cos
black='111726'; white='f5f5e8'; gold='ffcb17';azure='278dff';lemon='ffe338'
cobalt='1546c3';teal='21adbc';indigo='171950';coral='ff4224';orange='ff8113'
def rgb(x):return np.array([int(x[i:i+2],16) for i in [0,2,4]],'f4')
def soft(a,b,v):
    t=np.clip((v-a)/(b-a),0.,1.)
    return t*t*(3.-2.*t)
def phase(v):return v-np.floor(v)
def repeat(v,span,amount=.5,aa=.04):
    d=abs(phase(v/span+.5)-.5)
    return soft((amount+aa)*.5,(amount-aa)*.5,d)
def paint(row):
    i=row.id
    H,W,snout,sl,L,ped,tail,fork,dip,eye,elev,crest=dimensions(row)
    rng=np.random.default_rng(i+454710)
    # Side projection, in body lengths. Positive v is towards the dorsal fin.
    N=1024
    m=392 if row.form in ('sail','banner','queen') else 336
    if row.form=='banner' or row.form in ('bat','spade','pompano'):m=512
    if H<.178 and row.form!='dart':m=291
    x=(np.arange(N,dtype='f4')[None,:]+.5)/N
    y=(m-.5-np.arange(2*m,dtype='f4')[:,None])/N
    def field(h,w):
        g=rng.standard_normal((h,w),dtype='f4')
        return zoom(g,(2*m/h,N/w),order=1)
    fine=field(231,371)
    noise=field(31,53)
    macro=field(7,11)
    u=x+.00059*fine+.00181*noise
    v=(y+.0005*fine+.00114*noise)/H
    a=abs(v)
    uv=noise*.004+macro*.0069
    eyeX,lat,rs=orbit(row)
    eq=PchipInterpolator(*[A(shape(row))[:,0],A(shape(row))[:,1:]],axis=0)
    eyeY=(eq(eyeX)[2]+eq(eyeX)[1]*lat)/H
    col=np.empty((2*m,N,3),dtype='f4');col[:]=rgb('a7c7ce')
    def fill(c):col[:]=rgb(c)
    def lay(c,t):
        if type(c)==str:c=rgb(c)
        t=np.asarray(t)
        if t.ndim==2:t=t[...,None]
        col[:]+=(c-col)*t
    def band(c,d,w,b=.004):lay(c,soft(w+b,w-b,abs(d)))
    def bar(c,x,w=.024,curve=.0,tilt=.0):band(c,u-x-tilt*v+curve*v*v,w)
    def dot(c,x,y,r,z=None):
        dist=np.hypot((u-x)/r,(v-y)/(r/H if z is None else z))
        lay(c,soft(1.06,.935,dist))
    def rim(c,x,y,r,th=.009,z=None):
        d=np.hypot((u-x)/r,(v-y)/(r/H if z is None else z))
        band(c,d-1,th/r,.002/r)
    def brow(c=black,w=.037,k=.057):
        band(c,u-eyeX-(v-eyeY)*k,w)
    def edge(c,threshold=.96,b=.036):lay(c,soft(threshold-b,threshold+b,a+.75*(u-.41)**2))
    def tailcoat(c,at=.82,b=.007):lay(c,soft(at-b,at+b,u))
    def face(c,until=.256,curve=.034):lay(c,soft(until+.009,until-.009,u+curve*v**2))
    def spots(c,t=.036,sz=.22,amount=.83,region=1.,dil=1.):
        p=(v*H+uv*.43)/(t*dil)
        q=(u+uv*.71)/t+.46*(np.floor(p)%2.)
        ij=(np.floor(p).astype(int)%91,np.floor(q).astype(int)%129)
        def rand():return rng.random((91,129),dtype='f4')[ij]
        dx=phase(q)-.5+(rand()-.5)*.417
        dy=phase(p)-.5+(rand()-.5)*.42
        dist=np.hypot(dx,dy)
        r=(.72+rand()*.547)*sz
        lay(c,region*soft(r+.05,r-.05,dist)*(rand()<=amount))
    def scale_field(size):
        t=(v+.0021*noise+.43*(u-.453)**2)*H/size
        s=(u+.0039*noise+.0141*v)/size*.781+.5*(np.floor(t)%2.)
        g=phase(s)-.5;b=phase(t)-.5
        return ((g+.251-.96*b*b+.024*fine)**2)**.5
    mottle=sn(19.*u+2.*v)+.51*noise+.38*macro
    if i<=12:
        if i==1:
            fill('62a1ef')
            lay('c9e9ff',soft(-.29,-.87,v))
            lay(white,soft(.365,.354,u+v*.026)*soft(-.061,-.307,v))
            face('0f1b34',.263,.088)
            lay(gold,soft(.89,.952,v))
            tailcoat(black,.779);tailcoat('f7fedc',.827)
            lay(black,soft(.482,.531,a)*soft(.82,.86,u))
            band('0e1c2c',u-.954+.067*abs(v),.013)
        elif i in (2,7):
            fill('ece4c6' if i==7 else 'ebad30')
            line=v+.134*(u-.35)+.18*sn(3.1*u)+.211*u**3
            shift=.159 if i==2 else .123
            mask=soft(-.548,-.446,v) if i==2 else 1.
            lay('1d1c31',repeat(line,shift,.611 if i==2 else .437)*mask)
            lay('5bd3f9' if i==2 else '5a83d8',repeat(line,shift,.268 if i==2 else .09)*mask)
            if i==2:lay('bbe6e2',soft(-.39,-.542,v))
            else:dot('f17d2a',.361,-.153,.028,.089);dot(orange,.743,.0,.036,.055)
            edge(indigo,1.02);edge(azure,1.19)
            tailcoat('2b3049',.831)
            band('5094eb',u-.912-.133*a,.014)
        elif i==3:
            fill('e9e9cd');lay('d9d160',soft(.26,.97,v)*.49)
            brow(w=.021,k=.02)
            for x1 in [.281,.405,.527,.651,.763]:bar(black,x1,.019,.012,-.006)
            tailcoat('dad6a9')
        elif i==4:
            fill('a6a095');tailcoat('525359',.44,.038)
            edge('604d47',.852)
            dot('334999',.358,.331,.119,.142);dot('ff8414',.351,.359,.109,.107)
            tailcoat('453f43',.796);band('efeee4',u-.959-.061*a,.021)
        elif i==5:
            fill('1b1b22');edge(white,1.073);edge('f87c25',1.117)
            lay('f8640f',soft(1.05,.964,np.hypot((u-.665)/.096,(v+.121)/np.maximum(.08,.326-1.97*(u-.651)))))
            tailcoat(white,.811);tailcoat('ef6720',.845);tailcoat(black,.919)
            bar('eee5d0',.178,.006,.008)
        elif i==6:
            fill('62413d');lay('f6a22b',soft(-.11,-.74,v)*.71)
            dot('161b26',.146,.159,.149,.733)
            lay(white,soft(.175,.155,u-v*.127)*soft(.35,.29,v))
            lay(coral,soft(.93,1.01,v)*soft(.281,.428,u))
            edge('312854',1.14);tailcoat('bbc5cf',.798);bar('6254a4',.863,.024)
        elif i==8:
            fill('2554bc');lay('6375ea',repeat(v-.13*sn(u*4.),.084,.227)*.78)
            edge('262c86');edge('5bd7ff',1.19)
            dot(lemon,.745,.0,.034,.053)
        elif i==9:
            fill('472793');lay('161446',repeat(v+.191*sn(u*4.6),.088,.431)*soft(.226,.37,u))
            spots('1b1347',.021,.244,.86,soft(.33,.254,u));tailcoat(gold,.797)
        elif i in (10,11):
            fill('e8ce75' if i==10 else 'e6c454')
            q=u-.035*v+.03*v*v
            lay('5a4231',repeat(q,.147,.62))
            lay('e3a540',repeat(q,.147,.096))
            lay('553525',repeat(q,.037,.14))
            lay('513b35',soft(.222,.215,u))
            spots('f3cf6f',.018,.222,.82,soft(.246,.192,u))
            brow(black,.032,.077)
            tailcoat('efc056' if i==10 else '423c4e',.799)
            if i==11:spots('edd692',.027,.215,.93,soft(.816,.839,u))
        else:
            fill('8e8b82');face('4b4850',.225,.093)
            band('ffc064',v-4.323*(u-.112),.08,.013)
            face('ff8131',.041,.0)
            edge('14182b',.93)
            lay('d56226',soft(-.931,-.98,v))
            tailcoat(black,.824)
            for q in [.695,.762]:dot(orange,q,0.,.027,.095)
            band('edeee5',u-.874-.091*a,.021)
    elif i<=24:
        fill('fcdf4d')
        if i==13:
            band('2c1f22',v-1.43*(u-.274)-.478,.327,.061)
            bar(white,.258,.068,0.,.061)
            brow(black,.057,.056);dot(black,.793,.071,.044,.241)
            lay('c78721',repeat(u+v*.149,.038,.126)*.63)
        elif i==14:
            fill('f4eadd')
            lay('ffa02e',repeat(u-.211*v,.123,.407))
            face('f4d53a',.295,.101)
            for x1 in [.113,.219,.315]:bar(black,x1,.022,.028,.061)
            tailcoat(black,.795);tailcoat('faf2cd',.862);tailcoat(black,.931)
            edge('e7772d',1.112)
        elif i==15:
            fill('f2d298')
            lay('865283',repeat(v-.91*u,.107,.224))
            face(gold,.237)
            edge('2b283e',.843);edge(lemon,1.061)
            lay('ef502d',soft(-1.09,-1.113,v))
            brow();tailcoat(white,.768);tailcoat('edbd41',.866)
        elif i==16:
            fill('b28052');face('fff7e3',.264)
            band('fdf0d6',u-.418,.062,.054)
            spots('cfad7d',.019,.222)
            tailcoat(gold,.811);brow('172540',.031,.012);face(black,.022,.0)
        elif i==17:
            fill('aeaeb0')
            lay('f6af35',soft(-.36,-.81,v))
            face('edbe51',.136)
            dot(white,.606,.71,.242,.653)
            dot('151820',.62,.776,.228,.632)
            tailcoat('edc642',.804)
            band(black,u-.875,.014)
        elif i==18:
            fill('fbf6ef')
            lay('462e38',repeat(u-.181*abs(v-.191),.045,.194))
            lay(gold,soft(.48,.743,v))
            brow();bar(black,.685,.053,-.015,-.063);tailcoat(lemon,.758)
            bar(black,.871,.031)
        elif i==19:
            fill('f6eddb');spots(black,.027,.27,.87,soft(-.57,.53,v))
            lay('2d282a',soft(.31,.786,v+noise*.13))
            edge(gold,.924);dot(black,.771,.091,.056,.172);tailcoat(gold,.824);brow()
        elif i==20:
            fill('fcd539');lay('c08e39',repeat(u-.014*v,.059,.151)*.407)
            brow('6199da',.046,.07);brow('0f192d',.035,.07);tailcoat('ffdd76',.806)
        elif i==21:
            fill('f7efd2');lay('282530',repeat(u+.181*abs(v-.081),.051,.21))
            edge('e7a337',.94);brow();tailcoat('ffae20',.792);bar(black,.889,.044)
        elif i==22:
            fill('eee6c4');lay('795931',repeat(u+.121*abs(v),.039,.228))
            edge(gold,.907);brow()
            dot(white,.684,.294,.108);dot(black,.684,.294,.084)
        elif i==23:
            fill('eeeade')
            for x1,w1 in [(.259,.033),(.409,.051),(.567,.051),(.743,.067)]:
                bar('493932',x1,w1+.007,.019,.021)
                bar('f78a23',x1,w1,.019,.021)
            edge(gold,1.124);dot(white,.719,.68,.077);dot(black,.719,.68,.056)
            bar(black,.843,.014);tailcoat('eee8d9',.888)
        else:
            fill('fbf7ed')
            lay('eebb22',soft(.654,.678,u-.048*v))
            for x1,w1 in [(.068,.029),(.196,.069),(.476,.093)]:bar(black,x1,w1,.0,-.091)
            lay('fffaf1',soft(1.09,1.293,v))
    elif i<=36:
        if i==25:
            fill('fa4614');lay('ffac1b',soft(.61,.0,a)*.624)
            for j,q in enumerate([.274,.39,.49,.58,.68,.741]):
                w=.036 if not j else .013
                length=[.482,.794,.611,.73,.43,.29][j]
                dot('251a26',q,.222,w,length)
            edge('891d42',.93)
            lay('3732b5',soft(.851,.92,a)*soft(.547,.61,u))
            lay('47b9ef',soft(.887,.926,a)*repeat(u+.032*v,.028,.31)*soft(.57,.65,u))
            tailcoat('ff7337',.807)
        elif i==26:
            fill('43246c');dot('bf3041',.444,-.116,.32,.86)
            lay('ff7928',soft(.332,.441,u)*soft(.801,.284,a))
            lay('512158',repeat(u+.002*noise,.043,.45)*soft(-.92,.38,v)*soft(.196,.382,u))
            edge('201460',.723);edge('2d71fa',1.08);tailcoat('312c7f',.799)
        elif i==27:
            fill('ffdc20');rim(azure,eyeX,eyeY,.053,.008)
            band(azure,u-.321+.043*v**2,.007)
            edge(azure,1.136);bar(azure,.962,.009)
        elif i==28:
            fill('c46739');lay('f7a222',soft(-.091,-.75,v))
            spots('321c23',.026,.243,.81,soft(-.407,.391,v))
            edge('4c2020');edge('3366fe',1.07)
        elif i==29:
            fill('222759');face('ffbd29',.227,.017)
            rim('3197ed',eyeX,eyeY,.044,.008);edge(cobalt,1.067)
        elif i==30:
            fill('cbbc75');lay('2352a1',soft(.027,.16,scale_field(.032)))
            face('113982',.326,-.013)
            lay('42c4f4',repeat(sn(47*u+noise*.235)+sn(v*13.3+macro*.491),.89,.263)*soft(.32,.286,u))
            band(gold,u-eyeX-.126*(v-eyeY),.058)
            tailcoat('f9ae23',.811);edge('27226d',.957)
            dot('1b2043',.686,.801,.076)
        elif i==31:
            fill('ffb332')
            spots(azure,.025,.169,.78)
            d=u-.341+.089*v-.203*v*v
            band(azure,d,.113);band('172362',d,.097)
            band(azure,u-.691-.034*v,.089);band('151b46',u-.685-.034*v,.071)
            brow('0f1751',.051,-.077)
            lay(gold,soft(.76,.989,v));tailcoat('ffae2a',.824)
        elif i==32:
            fill('111b4d')
            rings=u+.155*v*v
            lay('1271c6',repeat(rings,.073,.161))
            lay('effffb',repeat(rings+.007,.191,.18));edge('2849ad',1.132)
        elif i==33:
            fill('1b2029')
            lay('e1b34d',soft(.181,.026,scale_field(.037))*soft(.245,.343,u))
            rim('e3b649',eyeX,eyeY,.037,.009)
            edge('393747',.974);tailcoat('252735',.829)
        elif i==34:
            fill('a66937')
            lay('1e64e9',repeat(v-.967*(u-.471)-4.4*(u-.425)**2,.227,.161))
            rim('3b9bff',.325,.412,.034,.009)
            tailcoat('faf1d2',.826)
        elif i==35:
            fill('2faaa8')
            lay('e6be50',soft(.139,.011,scale_field(.026)))
            edge('ffb91a',.766);edge('287bee',1.092)
            face('398d99',.236,.048)
            dot('122c65',.222,.64,.074,.171)
            rim('45befd',.222,.64,.075,.011,.173)
            tailcoat(gold,.793)
        else:
            fill('ffdd31')
            lay(black,soft(-.734,-.821,v));lay(white,soft(-.912,-1.063,v))
            dot(black,.318,.176,.027);dot(black,.155,.613,.031)
            band('486ba2',v-eyeY+.116,.052,.019)
    elif i<=46:
        fill({37:'201d21',38:'f53a18',39:'542f22',40:'c1341d',41:'fa9b93',42:'ff9c4e',43:'fa8020',44:'232326',45:'94222e',46:'ff7815'}[i])
        if i in [37,39,44]:face(orange,.189,.051)
        if i in [37,39,44]:
            lay('fd9b23',soft(-.236,-.844,v))
            tailcoat('ffd642' if i!=39 else '754026',.81)
        if i in [38,40]:
            dot('602428' if i==38 else '21202b',.506,.059,.236,.771)
            lay('fc3f12',soft(.752,.861,v));tailcoat('f96721',.786)
        if i==45:edge('581328',.947)
        if i in [41,42]:
            line=eq(np.clip(u,.007,L))[:,:,1]+eq(np.clip(u,.007,L))[:,:,2]
            lay('fff7ef',soft(line-.031,line-.019,y))
            if i==41:bar(white,.254,.018,.009,-.038)
            tailcoat('ffdfc9',.826)
        else:
            widths={37:.053,38:.049,39:.052,40:.033,43:.064,44:.047,45:.034,46:.047}
            w0=widths[i]
            bar(black,.222,w0+.008,.029,-.028)
            bar('f2f6ff',.222,w0,.029,-.028)
            if i==39:
                dot('f2f4f4',.581,.764,.112,.743)
                band(white,u-.923+.053*a,.022)
            if i in [37,43,44,45,46]:
                centre=.491+(.154 if i==44 else .073)*v*v*.49
                if i==46:centre-=.074*np.exp(-v*v*14.)
                if i==44:centre+=.091*v
                ww=.029 if i==45 else (.083 if i==37 else .061)
                band(black,u-centre,ww+(.022 if i==46 else .007));band(white,u-centre,ww)
            if i in [37,45,46]:
                bar(black,.776,.036,.018);bar(white,.776,.027,.018)
            if i==46:
                edge(black,1.082);bar(black,.954,.014,.061)
    elif i<=56:
        fill('eee9d9')
        if i in [47,48]:
            for x1 in [.166,.401,.651]:bar('18212a',x1,.064,.031,-.027)
            if i==48:tailcoat('1a1c25',.819)
            else:tailcoat('c9d6d5',.854)
            edge(black,1.171)
        if i==49:
            fill('141923');dot(white,.167,.579,.039,.127);dot(white,.437,.391,.046)
        if i==50:
            fill('dcd3ce');lay('92887e',soft(.331,.0,u))
            bar(black,.314,.081,.007,-.045)
            spots('5b7ca7',.029,.227,.76,soft(.383,.194,u));edge(black,.943)
        if i in [51,52,53,54]:
            fill('2458db');lay('35b5fd',soft(-.62,.72,v)*.511)
            lay('66c6ff',soft(.115,.0,scale_field(.019))*.55)
            band('83e2fb',v-eyeY,.052,.026)
            if i==51:tailcoat(gold,.702,.009)
            if i==52:
                lay('ffd415',soft(-.314,-.401,v-.64*(u-.251)))
                tailcoat('ffdf28',.731)
            if i==53:
                edge('ffa22d',.751);tailcoat('ffd722',.774)
            if i==54:lay('102441',soft(.061,.01,abs(a-3.381*(u-.66)))*soft(.766,.81,u))
        if i in [55,56]:
            fill('d5dfde')
            if i==55:lay('e7bd27',soft(.026,.57,v))
            for x1 in [.172,.298,.442,.586,.715]:bar('20212a',x1,.033,.009,-.042)
            tailcoat('d4ddd4',.808)
            if i==56:lay('182135',soft(.071,.014,abs(a-2.81*(u-.646)))*soft(.739,.793,u))
    elif i<=68:
        if i in [57,58]:
            fill('724087')
            lines=v+.071*sn(11.*u)+.18*u**4
            lay('fd8237',repeat(lines,.291 if i==57 else .214,.463))
            face('e86244',.204,.027)
            for y1 in [eyeY+.081,eyeY-.072]:band(white,v-y1,.027,.012)
            tailcoat('92ac43',.751)
            rim('4cd4fb',.742,.209,.017,.005);dot(black,.742,.209,.015)
        elif i==59:
            fill('ffdd2a');edge('ffb51a',1.002)
            dot(black,.272,.851,.017);rim(white,.272,.851,.018,.003)
        elif i in [60,61,62,64]:
            fill('23b992')
            v0=v+.072*sn(u*23.)+.031*sn(u*91.+v*4.)+.126*sn(19.*u+v*7.)*soft(.336,.181,u)
            lay('f35963',repeat(v0,.282 if i==60 else .347,.424 if i!=62 else .24))
            if i==60:tailcoat('1e4963',.947)
            if i==61:
                lay('ed594b',repeat(u+.006*sn(8*v),.074,.322)*soft(.16,.281,u))
                dot(black,.497,.989,.022)
            if i==62:
                tailcoat('3252b9',.792);dot('fbda2b',.86,.0,.052,.813)
            if i==64:
                for x1 in [.268,.354,.441,.547,.652,.747]:dot('263e40',x1,.746,.027,.772)
        elif i==63:
            fill('43ae69');face('236dce',.269,.0)
            bar(black,.311,.078);bar(white,.311,.036)
            tailcoat('b6df7a',.816)
        elif i==65:
            fill('1a8685');lay('19595d',soft(.597,-.641,v));face('0f756b',.166)
            band('8ac5cf',u-.333+.067*v,.026,.042)
            edge('3667b7',1.128)
        elif i==66:
            fill('40539a');lay('39bde4',soft(.361,-.688,v));face('d35630',.241,.018)
            bar('811e72',.269,.058,.026,-.031);edge('fe449f',.957);tailcoat('bd3276',.806)
        elif i==67:
            fill('bd402d')
            spots('3f9eff',.027,.342,.961,soft(.204,.685,u))
            for h in [-.024,.391,.709]:
                band('3ad7ce',v-h-.181*sn(13*u),.037,.019)
            tailcoat(gold,.796)
        else:
            fill('f1e3cf')
            spots('171d22',.031,.447,.971)
            dot('e66a22',.292,-.627,.087,.227)
            spots('262832',.031,.298,.612)
    elif i<=76:
        if i==71:
            fill('ad4c25')
            p=v+.114*sn(u*21.+v*2.7)+.014*noise+.051*sn(u*58.+v*.7)
            lay('61a8ff',repeat(p,.174,.281))
        elif i==75:
            fill('e2d3b6')
            # Voronoi seams around irregular honeycomb blotches.
            s=(u+uv*.45)*24.;t=(v*H+uv*.28)*24.
            d1=np.full_like(v,7.);d2=d1.copy()
            a0=rng.random((65,102,2),dtype='f4')
            for k in range(-1,2):
                for j in range(-1,2):
                    ox=np.floor(s)+j;oy=np.floor(t)+k
                    jitter=a0[ox.astype(int)%65,oy.astype(int)%102]
                    dist=np.hypot(s-ox-.173-.65*jitter[...,0],t-oy-.173-.65*jitter[...,1])
                    d2=np.minimum(d2,np.maximum(d1,dist));d1=np.minimum(d1,dist)
            lay('6e4b39',soft(.031,.16,d2-d1)*soft(.709,.481,d1))
        elif i==74:
            fill('9aa79c');lay('667061',soft(.083,.861,mottle+v*.89)*.82)
            spots('362f28',.041,.182,.718)
        else:
            fill({69:'ea431c',70:'6c4f3c',72:'be4724',73:'de592f',76:'ad3c62'}[i])
            if i==70:lay('aa9477',repeat(u+.006*noise,.107,.356,.257)*soft(.287,.478,u)*.56)
            if i==72:
                for j in range(6):dot('362722',.232+j*.095,.816-.042*j,.033,.292)
            if i==76:lay('faaa53',soft(.37,-.731,v));edge('f9e767',1.116)
            spots('263254',.034,.241,.941)
            spots('44beff',.032,.171,.91)
            if i==76:
                tailcoat('d75364',.72);lay(lemon,soft(.44,.781,a)*soft(.733,.776,u))
    elif i<=84:
        fill({77:'249684',78:'cbae48',79:'183930',80:'259f91',81:'45a78c',82:'efe5c3',83:'4e7666',84:'1d8b6c'}[i])
        if i==82:
            face('e45c2c',.243,.017)
            dot(black,.343,.957,.031);rim('fb9829',.343,.957,.033,.005)
        else:
            if i==80:tailcoat('a93069',.58,.242)
            s=scale_field(.039 if i!=83 else .061)
            lay({77:'77c5b6',78:'56c1e1',79:'058276',80:'d38574',81:'e27f81',83:'92a471',84:'86c580'}[i],soft(.229,.037,s)*soft(.277,.35,u))
            face('2b7065' if i!=78 else '72ac8a',.286,.031)
            if i!=83:
                v0=v+.139*sn(17*u+v*2.)-.664*(u-.149)
                lay('45d6d3',repeat(v0,.249,.327)*soft(.38,.261,u))
                edge('3769be',1.123)
            if i==81:dot('cbe3ca',.719,.0,.066,.305)
            if i==84:
                dot('ffd326',.305,.134,.028,.163);tailcoat(gold,.79)
            if i==83:face('bf9784',.104,-.026)
            if i==77:
                band('e3ab79',v+.16+.971*u,.072,.037)
    elif i<=88:
        if i==85:
            fill('c7d1d0')
            edge('26282b',.894)
            for q,w1 in [(.149,.056),(.361,.068),(.586,.061)]:
                bar('121820',q,w1,.0,-.096)
            tailcoat('1a1a27',.752)
            spots(white,.032,.261,.682)
        elif i==86:
            fill('e8e4d4');face('bcc76a',.41,.013)
            bar('202528',.397,.052,.01,-.017)
            spots('ac4749',.044,.298,.96,soft(.43,.448,u))
            dot('cd3531',eyeX,eyeY,.071)
        elif i==87:
            fill('b9a281');bar('362a26',.397,.031)
            spots('61453a',.024,.21,.73,soft(.423,.442,u))
        else:
            fill('f25c3c');lay('fcae7d',soft(.14,-.677,v))
            dot(black,.561,.387,.047);dot(black,.724,.009,.027)
    elif i<=92:
        fill(gold)
        if i in [89,90]:
            face('eeeadd',.314,.047)
            brow('1c1c23',.072,.087)
            dot('1a1a1e',.234,-.666,.076,.691)
            band(black,u-.17-.176*v,.044)
            if i==90:dot(black,.583,.012,.051)
        elif i==91:
            fill('557993')
            spots('e4a248',.045,.31,.968)
            dot('ffdf31',.651,.51,.06)
        else:
            lay('59c4e8',repeat(u+.044*sn(v*3.+u),.051,.393))
            for q in [.092,.257]:bar(black,q,.038,.0,.119)
    elif i<=98:
        fill({93:'e899a0',94:'9c389b',95:'ee7a99',96:'ca5fbb',97:'cb3069',98:'e13e46'}[i])
        if i==93:
            spots('f18d2c',.116,.373,.91,dil=.808)
            tailcoat('e7bd48',.789)
        elif i==94:lay('f9b52d',soft(.61,.747,v))
        elif i==95:
            lay('ffc438',soft(.187,.621,v));edge('c53478',1.017)
            band('c73279',v-eyeY-(u-eyeX)*2.47,.047,.014)
            tailcoat('ffb13c',.819)
        elif i==96:lay('ffca28',soft(-.01,.126,v+.41*(u-.25)))
        elif i==97:
            band('fd9066',v-.277+(u-.177)*2.,.085,.021);dot('d5133a',.399,-.129,.041,.167)
            lay('786fd6',soft(-.86,-1.072,v))
        else:band('b5318b',v-.12+u*.236,.22,.07)
    elif i>=301:
        from shelf_pigment import surface
        surface(row,u,v,a,H,L,mottle,macro,fine,noise,eyeX,eyeY,fill,lay,band,bar,brow,face,dot,rim,tailcoat,edge,spots)
    else:raise ValueError(i)
    # Staggered imbricated scales. Their texture is screened off over lips,
    # eyes, and the soft part of the fins. Colour is baked, gloss remains live.
    scaleSize=.016 if i<=24 else (.032 if i in range(77,85) else (.022 if 37<=i<=56 else .017))
    scales=scale_field(scaleSize)
    edgeMask=soft(.10,.0,scales)
    salience=soft(.224,.339,u)*soft(.903,.747,u)*soft(1.18,.76,a)
    texture=(edgeMask*-.187+.119*soft(.167,.041,abs(scales-.171)))*salience
    if row.form in ['puffer','toby','cow','trunk']:texture*=.16
    if row.form in ['soldier','squirrel']:texture*=1.34
    texture+=.053*fine+.042*noise+.017*macro
    texture+=.096*soft(.093,-.69,v)-.111*soft(.297,.944,v)
    # A narrow lateral line bends at the tail stock and skirts the orbit.
    lateral=v-.423+.624*(u-.364)+1.281*(u-.436)**2
    texture+=.117*soft(.019,.0,abs(lateral))*soft(.331,.377,u)*soft(.814,.676,u)
    texture-=.083*soft(.027,.0,abs(lateral+.022))*soft(.331,.377,u)*soft(.814,.676,u)
    col*=np.clip(1.+texture,.54,1.46)[...,None]
    col+=np.maximum(0.,.038*noise+.022*fine)[...,None]*118.
    # Extend the edge rows for the smallest mip levels.
    pixels=np.pad(np.uint8(np.clip(col,.0,255.)),((N//2-m,N//2-m),(0,0),(0,0)),mode='edge')
    path=ASSETS/'fauna'/(('shelf_' if i>=301 else 'garden_')+row.key+'.webp')
    Image.fromarray(pixels).save(path,method=4,quality=94)
    imp=path.with_suffix('.webp.import')
    if not imp.exists():
        src=(ASSETS/'fauna'/'kiirohagi.webp.import').read_text(encoding='utf8')
        params=src[src.index('[params]'):]
        imp.write_text('[remap]\n\nimporter="texture"\ntype="CompressedTexture2D"\n\n'+params,encoding='utf8')
    return f'{row.id} {row.key}'
if __name__=='__main__':
    items=catalog()
    if sys.argv[1:]:items=[r for r in items if str(r.id) in sys.argv[1:]]
    with ProcessPoolExecutor(max_workers=6) as pool:
        for msg in pool.map(paint,items,chunksize=1):print(msg,flush=True)
