"""The second guide plate. Regional pigment masks are kept separate
from the geometry in shelf.py to preserve scale and fin ray detail."""
import numpy as np
from chromatophores import soft,repeat,phase,black,white,lemon,gold,azure,cobalt,orange,sn,cs
def surface(row,u,v,a,H,L,mottle,macro,fine,noise,eyeX,eyeY,fill,lay,band,bar,brow,face,dot,rim,tailcoat,edge,spots):
    i=row.id
    silver='d8e2de';red='d8462e';choc='472824';cloud='fff3d4';ink='111827'; lagoon='1bbccc'
    dx=(u-eyeX);dy=(v-eyeY)*H
    line=v+.11*(u-.25)+.64*(u-.354)**2+.022*noise
    sun=soft(-.86,.93,v)*.77
    belly=soft(.0,-.76,v+.24*(u-.294)**2)
    fins=soft(.78,.827,u)+soft(.964,1.,a+1.86*(u-.35)**2)*soft(.763,.66,u)
    fins=np.clip(fins,0.,1.)
    def fork(c):
        lay(c,soft(.8,.84,u)*soft(.12,.36,a))
    def stripes(c,dist,width=.33,curve=.0,mask=1.):
        lay(c,repeat(line+curve*(u-.326)**2,dist,width,.054)*mask)
    def seesaw(c,r=.066,w=.38,tilt=.0):
        lay(c,repeat(u+v*tilt+.016*sn(v*3.)+.0011*noise,r,w))
    def squiggle(color,n,amplitude=.3):
        h=sn(u*n+v*4.+noise*.23+1.43*sn(v*5.+u*37.))+amplitude*cs(v*19.+u*33.)
        lay(color,soft(.323,.025,abs(h)))
    def radial(c,f=18):
        angle=np.arctan2(dy,dx)
        d=np.hypot(dx,dy)
        lay(c,soft(.731,.945,cs(angle*f+1.4*sn(d*62)))*soft(.193,.086,d))
    if i<=312:
        if i==301:
            fill('237557');lay('435132',sun)
            lay('ed7733',repeat(u+.224*v+.075*sn(v*1.97),.068,.286,.051))
            tailcoat('fe9218',.821);dot('302623',.761,.0,.041)
            face('777b3b',.115);bar('34231d',.021,.012)
        if i==302:
            fill('bdb4a1');lay('72695c',sun)
            seesaw('837865',.149,.17,-.071)
            spots('584d4a',.025,.201,.72)
            tailcoat('71645a',.839);edge('634f42',1.067)
        if i==303:
            fill('71bec3');lay('22619c',sun);lay('ffc62a',belly)
            for t in [.11,.18]:
                d=u-.248-.107*v+.082*v*v+t
                band(ink,d,.018);band('54d9ff',d,.009)
            for k in range(6):
                band('1785ce',dx-.059*sn(4.3*v)-.021*k,.004)
            tailcoat('236bb4',.773);edge('112358',.995)
        if i==304:
            fill('97a445');spots('4a432e',.038,.326,.92,1.,.79)
            face('b8a352',.273);brow('1d2220',.063,.109)
            lay('252825',soft(.143,.031,u))
            tailcoat('c6a84a',.822);edge('1f201e',1.015)
            lay('151a1e',soft(.938,.957,u+.074*a))
        if i==305:
            fill('222936');lay('193d4b',sun)
            band('7cd9eb',a+.66*(u-.344)**2-1.,.034,.013)
            radial('718e80',12);tailcoat('182537',.76)
        if i==306:
            fill('35514a');lay('203a37',sun)
            spots('567465',.032,.252,.937)
            edge('a5cfcb',.925);edge(ink,1.21)
            tailcoat('efadbd',.805);fork('fc8995')
            lay('db982a',soft(.107,.045,u))
        if i==307:
            fill('70573c');lay('79471d',belly);squiggle('4b9bd4',114.,.61);radial(azure,19)
            edge(cobalt,1.168);tailcoat('376cc6',.818)
        if i in [308,309]:
            fill('d5b482');lay('fffada',belly)
            brow('222024',.035,.11);brow('4397e4',.017,.11)
            band(gold,v+.06-u*.24,.086,.01)
            if i==308:
                bar(black,.421,.087,.075,-.11)
                for k in range(3):band('a8d2ff',u-.236-.041*k-.047*v,.009)
                for k in range(4):band(black,u-.665+.039*k+.134*v,.014)
            else:
                lay(black,soft(-.027,.017,.57-v-abs(u-.62)*4.78)*soft(.142,.115,u-.61))
                band(black,u-.411-.124*v,.061)
                band(gold,u-.761+.094*a,.021)
            tailcoat('f0dbb4',.834);band('152357',u-.759+.051*a,.012)
            face('ecbe5b',.076,.023)
        if i==310:
            fill('9d8459');lay('654933',sun);lay(white,belly)
            dot(white,.184,-.271,.097,.553);bar('463020',.335,.042,.082,-.039)
            band('b0cfeb',u-.36+.09*v*v,.008);tailcoat('b5997f')
        if i in [311,312]:
            fill('819490' if i==311 else 'a5aaa3')
            lay('68645e',sun)
            if i==311:
                dot('2a74c5',.187,-.438,.134,.398)
                spots('4e6460',.022,.221,.951)
                tailcoat('455569',.723);edge(gold,1.19)
                lay(gold,soft(.943,.972,u+.073*a))
            else:
                for sign in [-1,1]:lay('655950',repeat(u+.131*v*sign,.037,.161))
                tailcoat('ba3059',.741);edge(gold,1.18)
            for y in [-.19,-.098,.014]:band('65a6c9',v-y+.02-u*.11,.019)
    elif i<=326:
        if i==313:
            fill('c9b89b');squiggle('382f2d',143.,.823);radial('211d20',23)
            edge('a3987c',1.098);tailcoat('796859',.793)
        if i==314:
            fill('c8bba5');lay('939891',sun)
            spots('212524',.146,.211,.61)
            dot('292a2e',eyeX,eyeY,.073)
            face('1a2428',.087);tailcoat('a6a085')
        if i==315:
            fill('eee8dd');lay('bdb8aa',sun)
            spots('302d2e',.041,.237,.986,soft(-1.31,-.611,v));tailcoat('ae9d86')
        if i==316:
            fill('cdc69c');stripes('845334',.173,.422,.051);lay(white,belly*.66)
            dot(black,.282,-.14,.034);tailcoat('dbc882')
        if i==317:
            fill('f6f0d9');spots('644329',.038,.207,.78)
            for j in range(4):
                dot(black,.153+j*.193,.751,.062 if j in (0,3) else .082,.827 if j in (1,2) else .512)
            tailcoat('fbdb4e',.848);brow('30282a',.033)
        if i==318:
            fill('a76627');lay('d89f4a',belly)
            spots('64e4e9',.031,.221,.96);dot(ink,.554,.593,.056);rim(lagoon,.554,.593,.056,.0051)
            radial('42cbdf',10);tailcoat('e9b55e')
        if i==319:
            fill('e6e6cd');spots('c37b38',.054,.263,.916)
            for j in range(3):
                x=.21+j*.212
                dot('4ea4bc',x,.861,.094,.9)
                dot('55341d',x,.861,.084,.819)
            tailcoat('cab685')
        if i==320:
            fill(white);lay('a68340',soft(-.114,.028,v))
            dot(ink,.781,-.03,.051);brow('3172b5',.012,.171);tailcoat('f4dd8a')
            for k in range(3):band('41a7c2',line-.104*k,.021,.013)
        if i>=321:
            fill(['182e54','724627','201c1f','e8bd28','b29160','423c38'][i-321])
            if i==321:lay('196dc4',soft(.49,.34,v));band(gold,v-.441,.041)
            if i==322:
                y0=v*H/.073
                x0=(u+.001*noise)/.082+.5*(np.floor(y0)%2)
                cell=abs(phase(x0)-.5)+abs(phase(y0)-.5)*.46
                lay('f2c559',soft(.431,.395,cell))
            else:
                dots=[white,'fff4b7',white,'f8ebae','70cbe7',white][i-321]
                spots(dots,[.039,.051,.032,.067,.063,.029][i-321],.21,.89)
            if i==321:spots('f19729',.058,.226,.834,soft(.33,.117,v))
            if i==323:lay('de9233',soft(-.41,-.719,v))
            tailcoat(['28479b','a48438','dfb543','fed45b','c39d64','413b35'][i-321],.788)
    elif i<=336:
        fill('f1dfbd')
        lay(['af9f87','ddd39a','be9f82','aa6261','c54235','b89676','d76545','b68e6d','e48a72','e67f69'][i-327],sun)
        if i in (327,328,329,334,335,336):
            band([gold,gold,'2b2823','251b19',gold,'daaa39'][(327,328,329,334,335,336).index(i)],v-.168+.16*u,.114 if i in (327,329) else .071,.033)
        if i==327:dot('372f2c',.432,.086,.033)
        if i==328:lay(lemon,fins)
        if i==329:dot('271b19',.719,.042,.046);bar(white,.618,.031)
        if i==330:
            dot(gold,.662,.463,.086,.519);radial('76cede',9)
        if i==331:
            fill('ee6861');bar('641e24',.273,.064,.046);bar('612126',.55,.075,.033)
        if i==332:
            dot('ffc83a',.451,.273,.093,.344);dot(black,.716,.018,.049)
        if i==333:seesaw('7d3f37',.161,.467,-.013)
        if i==334:spots('633e22',.03,.21,.49)
        if i in (334,335):lay('87422f',repeat(u+.076*a,.048,.43)*soft(.738,.81,u))
        if i==336:stripes('d9674c',.393,.33,.12)
        if i in (327,328,330,332,335):fork(gold)
        if i in (331,333,336):tailcoat('d64c3d',.818)
    elif i<=348:
        warm=['b33b32','f6be18','f9bb09','ae7155','bc362d','f3dbbd','d9d5c2','cfb387','d0b894','ceb89b','9b2e2e','838c96'][i-337]
        fill(warm)
        lay(cloud,belly*(.15 if i in [338,339] else .44))
        lay('3b2023',sun*.221)
        if i==337:
            edge('771a22',1.032)
            tailcoat('8e231d',.814);spots('df7948',.026,.229,.795)
        if i in (338,339):
            for j in range(5 if i==338 else 4):
                d=v-.706+.316*j+1.45*(u-.29)**2+.099*(u-.28)
                band('45546e',d,.074,.016)
                band('57c5ff',d,.049,.016)
            if i==338:dot('221d28',.562,.281,.049)
            else:lay('ffdf88',soft(-.45,-.63,v))
            tailcoat(gold,.79)
        if i==340:
            squiggle('4bacc4',83.,.47);lay('b55a39',belly*.463)
            spots('3885aa',.04,.193,.673)
        if i==341:
            stripes('9e2a24',.121,.23)
            tailcoat('7c2926',.789);edge('872e28',1.07)
        if i==342:
            for x,k,w in [(.149,.106,.062),(.371,-.026,.102),(.648,-.039,.086)]:bar('b43e2a',x,w,.007,k)
            fork('c84833')
        if i==343:
            dot('2f2b2c',.541,.363,.052)
            lay('e2b239',fins)
        if i==344:
            tailcoat(ink,.807);lay('e1decb',soft(.95,.968,u+.063*a))
            stripes('cd9a60',.124,.33,.14)
        if i==345:stripes('d48c2b',.178,.48,.66)
        if i==346:
            stripes('654136',.213,.39,.089)
            lay('6d382f',repeat(u-.025*v,.106,.23)*soft(-.09,.31,v))
            dot('3f2928',.748,.041,.047)
        if i==347:
            spots('d26348',.027,.273,.783)
            edge('65242b',.984);tailcoat('952f32',.801)
        if i==348:
            lay('212736',fins);lay('ece9e0',soft(-.166,-.697,v))
            bar(ink,.133,.062,.017,.059)
    elif i<=356:
        fill(['e45732','cf3629','b73c36','8b564e','c82c21','db3f24','cd3b24','ae4736'][i-349])
        lay('f4c5ac',belly*.55)
        face('c53225',.248)
        if i in [349,350,351,352]:
            scale=.029 if i!=351 else .022
            spots('ffbc92',scale,.303,.93,soft(.186,.309,u))
            bar('612323' if i!=350 else '371b1a',.259,.024,.077,.011)
            if i==349:lay('ff901e',fins*soft(.0,.66,v))
            if i==351:stripes('592a22',.167,.29,.2)
            if i==352:
                lay('482525',fins)
                edge('252226',1.14);fork('382122')
        else:
            stripes('f5deb9',.181 if i!=354 else .128,.44 if i!=354 else .19,.34,soft(.158,.29,u)*soft(.891,.773,u))
            bar(white,.238,.013,.051,.0)
            tailcoat('dd4c28',.821)
            if i==354:bar('ffd9bb',.226,.017,.051,.031)
            if i==355:dot('e3f1e8',.741,.21,.057,.293)
            if i==356:dot('252633',.271,1.074,.052,.471)
        band(white,a+1.638*(u-.376)**2-1.247,.043,.022)
        if i!=352:fork('db422e')
    elif i<=368:
        fill('cddad9')
        back=['247d96','517d7a','326485','657d84','e4ab24','779191','91a7a1','75a0a7','55787e','497463','2b678a','50789c'][i-357]
        lay(back,soft(-.118,.816,v));lay('f6ece0',belly)
        band('dbf5ef',line-.17,.043,.048)
        lay('607577',fins)
        if i==357:
            spots('122839',.043,.151,.714,soft(-.11,.27,v))
            spots('03b3e3',.04,.21,.57,soft(-.37,.33,v));lay('176cc3',fins)
        if i==358:
            dot('1d2427',.222,.528,.027);edge('2d4246',1.05)
            rim('bfbe76',eyeX,eyeY,.036,.0061)
        if i==359:
            band('9ab940',line-.071,.038,.033);fork('4c703c')
        if i==360:
            spots('cb8e37',.041,.214,.852,soft(-.31,.357,v));fork('adc3ab')
        if i==361:
            fill('efb61c')
            for j,x in enumerate([.119,.21,.274,.381,.456,.536,.627,.706]):
                bar('372d1e',x,.027 if j%2==1 else .012,.008,.036)
            tailcoat(gold,.764)
        if i in [362,363]:
            lay('233548',fins);lay('354757',soft(.19,.98,v)*.46)
            if i==362:
                for x in [.173,.303,.493,.585]:bar('354750',x,.023,.0,-.03)
            else:
                brow('41555b',.028,.04)
                spots('82878b',.068,.151,.76)
        if i==364:
            lay('ebb637',fins);dot('f3d182',.276,-.512,.081,.341)
        if i==365:
            lay('142638',fins)
            dot('ffda4c',.37,-.652,.079,.291);edge('202b33',.989)
        if i==366:
            band('e9bc3b',line,.108,.026);dot(ink,.212,.43,.017)
            tailcoat('c6be67',.773)
        if i==367:
            lay('2a6486',soft(.194,.22,v));band('83b3c9',v-.256,.031,.027)
            tailcoat('848963',.779)
        if i==368:
            fill('c7d7ed')
            for j in range(6):bar('17233e',.108+.127*j,.033+.011*sn(j*.91),.006,.007)
            edge('192343',.984);fork(black)
    elif i<=384:
        fill('e6d9bd')
        if i in [369,370,377]:
            c=['df8133','ab3924','c63221'][(369,370,377).index(i)]
            if i==377:
                stripes(c,.49,.24,.044)
                bar(red,.182,.021,-.133,.014);face(red,.061)
                edge(white,1.063)
            else:
                for j in range(7):bar(c,.089+.118*j,.022 if i==369 else .037,.018,.022)
                if i==369:
                    dot(ink,.276,1.28,.041,.448)
                    rim('ffe3b4',.276,1.28,.042,.006,.444)
                else:
                    spots('81d3e9',.031,.166,.904)
                    fork('df743a')
        if i==371:
            fill('efd128');spots('82deee',.033,.206,.711,soft(.51,.18,u))
        if i==372:
            fill('f2e8cd')
            for j in range(7):
                for k in [-1,1]:dot('e98222',.19+.088*j,.293*k,.019,.168)
            radial('27c3e2',6)
        if i==373:
            fill('ebeee0');face('e6ac2d',.281,.017)
            band('1092de',v-.213+.52*(u-.166),.14)
            tailcoat('e4ebe4',.687)
        if i==374:fill('ffe225');edge('db9d21',1.136)
        if i==375:
            fill('58c77d')
            for k in range(5):bar('d95736',.059+.058*k,.01,.041,.026)
            spots('e8783e',.073,.165,.94,soft(.23,.37,u));tailcoat('aace72')
        if i==376:
            fill('171b20');lay(white,belly)
            band('1dc2ff',line-.339,.16,.041);tailcoat('42474b',.878)
        if i==378:
            fill('dcc394');seesaw('936036',.158,.321,.011)
            spots('c07738',.042,.17,.791)
            dot(black,.78,.091,.044)
            band('32b6ca',line+.16,.027,.012)
        if i>=379:
            fill(['eeeae6','a38cc7','e0e5da','70c2b5','77c1e0','74b7d2'][i-379])
            if i==379:
                lay('973279',soft(.321,.842,u));tailcoat('74276c')
                edge('622782',.988);face('fcbe86',.067,.028)
            if i==380:
                face('ffc837',.134,.011);bar('663275',.171,.038,.056,.007)
                lay('ddcce4',belly*.6);tailcoat('eee9bf',.85)
            if i==381:
                lay('213044',soft(.36,.784,u));fork('151a2a');band('3ab3cc',line-.23,.063)
            if i==382:
                band('258bd7',line,.11,.061);lay('cbdfd7',belly*.68);tailcoat('759ead')
            if i==383:
                seesaw('c05c69',.044,.266,.031)
                face('9dbdcd',.123);tailcoat('74959f',.836)
            if i==384:
                edge('234984',.917);dot('203f78',.175,.03,.018)
                band('0ba4e0',line-.16,.048);fork('10284b')
    elif i<=390:
        fill('c6d6d5')
        lay('607474',sun)
        if i==385:
            fill('111822')
            # Track the outline of the juvenile dorsal and anal fins for a thin orange rim.
            top=(v>=0.)
            root=np.where(top,.221,.319)
            end=L-.062
            t=np.clip((u-root)/(end-root),0.,1.)
            # The actual outer rim is evaluated from the geometric fin-ray weight.
            lay('f06f20',soft(.092,.055,u))
            tailcoat('161c29',.821)
        if i in [386,387,388]:
            bar(ink,.165,.056,.014,-.024)
            bar('3c4648',.368,.061,.032,-.034)
            if i==386:
                tailcoat('c3c6bb',.821);edge('33423e',1.35);dot(ink,.336,-.668,.043)
            if i==387:spots('344244',.048,.153,.86,soft(.344,.533,u))
            if i==388:
                edge('bfac42',1.381);fork('d7b746')
                lay('e1b82c',soft(-.863,-1.034,v))
        if i==389:
            for x in [.116,.263,.381,.532,.674,.771]:bar('1e2229',x,.029,.0,.022)
            edge(ink,1.25)
        if i==390:
            seesaw('666e75',.149,.271,.0)
            tailcoat('acb7ae',.806)
    elif i<=400:
        fill('eeead8')
        if i in (391,392):
            if i==391:
                lay('272629',repeat(v+3.46*u-2.3*(u-.167)**2,.367,.451))
            else:stripes('222329',.331,.447,.032)
            lay('f5bc21',fins)
            spots('1e2223',.049,.274,.978,fins)
            face('f4ba32',.038)
        if i==393:
            fill('6f3726')
            for x,y,r in [(.161,.48,.073),(.238,-.377,.097),(.357,.581,.09),(.461,-.174,.086),(.583,.31,.086),(.687,-.26,.053),(.792,.13,.037)]:
                dot('fff6d8',x,y,r)
            spots(white,.083,.33,.9,fins)
        if i==394:
            lay('f4c52e',fins);spots('17191c',.041,.249,.881)
        if i==395:
            for j,x in enumerate([.125,.287,.451,.63,.748]):bar('282831',x,.044,.047,-.023)
            fork('27252f')
        if i==396:
            spots('6d4133',.036,.263,.91)
            face('bf8867',.071);tailcoat('7c4b3b',.918)
        if i in (397,398,399):
            if i==397:
                stripes('dfa831',.211,.431,1.179)
                lay('e5b92d',fins)
            if i==398:
                fill('efb439');stripes('418fb5',.193,.554,.233);tailcoat('32353f',.808)
            if i==399:
                stripes(gold,.191,.443);face('efc014',.337);lay(gold,fins)
                bar('171e29',.149,.039,.009,.038);bar('1c2429',.294,.04,.023,.039)
        if i==400:
            fill('8b8d8b');lay('303233',soft(.104,-.577,v));edge('4c5152',.991)
            tailcoat('353b3b',.796);fork('565e5c');bar('424548',.219,.024,.01)
    else:raise ValueError(i)
