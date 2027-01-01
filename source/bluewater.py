"""Offshore dive itinerary and curated animal encounters, in metres."""
from offshore import *
from scipy.ndimage import maximum_filter
import random
handoff={
 'J':'mola_mola kihada scomber_scombrus saba katsuo maiwashi urumeiwashi exocoetus_volitans shimaaji',
 'K':'caranx_ignobilis kihada katsuo kanpachi maiwashi katakuchi urumeiwashi sardina_pilchardus scomber_scombrus exocoetus_volitans istiophorus_platypterus rachycentron_canadum prionace_glauca',
 'L':'argyropelecus_aculeatus myctophum_punctatum kinmedai kuromutsu beryx_decadactylus macropinna_microstoma regalecus_glesne',
 'M':'taeniura_lymma toraFugu kibinago katsuo shirogisu bora kusafugu debasuzume kue aigo budai harisenbon tatsunootoshigo kagokakidai tsubameuo chinanago nishikianago',
 'N':'sphyraena_barracuda nenbutsu utsubo heterodontus_portusjacksoni aigo akahata ishidai kue mahata shibudai isaki shiroguchi minokasago odonus_niger',
 'O':'coryphaenoides_armatus ipnops_murrayi malacosteus_niger himantolophus_groenlandicus anoplogaster_cornuta hoplostethus_atlanticus bathypterois_grallator myctophum_punctatum chimaera_monstrosa',
 'P':'hokke nishin suketoudara madara saba shirozake kuromaguro shiira shishamo clupea_harengus lampris_guttatus',
 'Q':'tatejima nanyouhagi kakurekumanomi kiirohagi akanehanagoi rurisuzume debasuzume somewake fueyakko togecho napoleon hatatate honsomewake mandarin mongara royalgramma lutjanus_kasmira pygoplites_diacanthus zanclus_cornutus ostracion_cubicum',
 'R':'madai aji houbou suzuki kamasu isaki kurodai kasago mebaru matoudai umazurahagi torafugu tachiuo raja_clavata sparus_aurata'}
def setup(rows):
    for zone,animals in handoff.items():
        for k in animals.lower().split():
            assert k in rows,k
            if zone not in rows[k]['sites']:rows[k]['sites']+=zone
def outer_routes(add,rows,groups,traits):
    f=Offshore()
    clearance=np.fromfile(ASSETS/'ocean/clearance.pdat','f4').reshape(f.h.shape)
    gen=random.Random(96841)
    rr=gen.uniform;choose=gen.choice
    # The camera faces north, so the first pass of each big animal can be
    # composed against open water while juvenile schools fill the foreground.
    def cast(k,zone,n,x,y,z,r,v,phase=-1.56,ratio=.78,az=.0,spread=1.,size=1.,flow=1):
        px,pz,_=stations[zone]
        add(k,zone,n,px+x,y,pz+z,r,v,phase,ratio,az,spread,size,flow,1)
    cast("megaptera_novaeangliae","J",1,-5.3,-9.51,26.,41.,1.94,-1.56,.71,.012,1.,1.,1)
    cast("megaptera_novaeangliae","J",1,-6.,-8.91,25.,38.,1.81,-1.72,.70,.02,1.,.56,1)
    cast("balaenoptera_musculus","J",1,12.,-17.37,21.,68.,2.26,-1.78,.67,.09,1.,1.,-1)
    cast("stenella_attenuata","J",6,13.,-5.91,2.,19.,2.39,-1.92,.8,.14,.81,.98,1)
    # Several interlocking, individually animated shoals. The second
    # distribution uses pelagic herring, on the orcas' cold-water route.
    for key,n,band,angle,ratio,speed,size in [
            ('maiwashi',1632,3.17,0.,.95,1.32,1.056),
            ('katakuchi',910,2.78,2.29,1.18,1.23,1.085),
            ('urumeiwashi',812,3.46,4.56,.84,1.45,1.04)]:
        add(key,'K',n,25.47,-9.42,-488.56,band,speed,angle,ratio,0.,1.,size,1,2)
    add('nishin','P',1456,434.2,-10.54,-399.75,3.73,1.45,3.61,.81,0.,1.,.94,-1,2)
    cast("delphinus_delphis","K",8,2.,-8.16,11.4,18.,3.34,-1.53,.81,.22,.91)
    cast("tursiops_truncatus","K",4,2.6,-4.13,-13.,20.,2.68,1.61,.68,.21,1.2,1.,1)
    cast("stenella_attenuata","K",7,-13.,-14.11,6.,16.,2.89,-1.65,.72,-.83,.93,1.,-1)
    cast("orcinus_orca","P",3,-1.07,-7.63,22.,31.,2.43,-1.54,.732,-.21,.83,.94,1)
    cast("orcinus_orca","P",1,5.,-12.,-21.,19.,2.21,-1.68,.681,.09,1.,.7,-1)
    cast("lagenorhynchus_obliquidens","P",7,-11.2,-10.,-3.,16.,3.14,.71,.76,-.4,.94)
    cast("chelonia_mydas","M",1,-1.55,-3.48,1.11,4.8,.6,1.48,.81,.0,1.,1.12,-1)
    cast("eretmochelys_imbricata","M",1,3.7,-3.75,-3.36,6.25,.54,1.55,.91,-.17,1.,1.,1)
    cast("caretta_caretta","M",1,1.6,-2.4,-.76,7.77,.63,-1.84,.71,.1,1.,1.,-1)
    cast("taeniura_lymma","M",2,2.13,-5.77,3.,2.1,.29)
    cast("debasuzume","M",32,-2.62,-3.36,1.,3.2,.35)
    cast("sphyraena_barracuda","N",8,1.7,-12.6,8.3,6.7,.93,-1.71,.48,-.14,1.36)
    cast("isaki","N",14,.62,-14.7,7.61,5.32,.631,-1.56,.67,.06,1.6)
    # Cleaners, copperbands, tangs and darting anthias in the light above
    # the nursery. Keep the close passes staggered at different depths.
    cast("kakurekumanomi","Q",5,-2.,-5.11,5.,.64,.16)
    cast("acanthurus_leucosternon","Q",6,-1.2,-4.66,4.03,1.69,.39,1.44,.71,-.093,1.23,1.04,1)
    cast("chelmon_rostratus","Q",2,.71,-4.04,4.48,1.61,.285,1.57,.791,.07,1.09)
    cast("centropyge_loriculus","Q",4,.671,-4.661,5.41,.91,.241,1.69,.83,.02,1.21)
    cast("chaetodon_ornatissimus","Q",2,1.77,-4.94,4.97,.93,.332,1.38,.71,-.142,1.31)
    cast("chrysiptera_parasema","Q",26,-1.62,-3.82,3.21,2.44,.39,1.61,.68,.03,1.78)
    cast("pterapogon_kauderni","Q",15,-1.21,-5.24,5.31,.791,.17,.63,.812,.13,1.56)
    cast("zebrasoma_velifer","Q",2,1.69,-4.16,3.61,1.89,.36,1.73,.72,.006,1.22,.98,-1)
    cast("pseudanthias_bartlettorum","Q",21,-2.27,-3.34,2.,2.94,.382,1.19,.73,.14,1.67)
    cast("siganus_vulpinus","Q",3,.833,-5.03,5.735,1.21,.43,.791,.722,.17,1.142)
    cast("malacosteus_niger","O",3,2.41,-185.24,7.3,3.9,.52,-1.34,.73,.15,1.28)
    cast("pygoplites_diacanthus","Q",4,-.85,-4.26,4.4,1.76,.37,1.47,.68,.22,1.05,1.1)
    cast("honsomewake","Q",11,.03,-4.33,4.44,2.,.33,1.73,.64,-.09,1.6)
    cast("akanehanagoi","Q",45,1.23,-3.17,2.,3.,.48,1.77,.71,.04,1.72)
    cast("myctophum_punctatum","O",86,-.65,-183.06,9.,6.63,.69,-1.34,.78,.13,1.78)
    cast("coryphaenoides_armatus","O",4,.65,-187.42,6.,3.64,.61,-1.36,.65,-.37,.94)
    cast("vampyroteuthis_infernalis","O",2,3.,-185.43,8.4,1.335,.263,-1.08,.65,.19,1.81)
    cast("watasenia_scintillans","L",35,.3,-33.22,5.19,2.27,.229,1.773,.78,.1,2.38)
    cast("octopus_cyanea","Q",1,1.682,-6.879,5.41,1.143,.164,1.91,.697)
    cast("hapalochlaena_lunulata","M",1,-2.84,-7.41,5.821,.871,.134,1.76)
    cast("aurelia_aurita","L",9,.51,-32.19,5.12,1.88,.17,1.68,.74,.01,1.62,1.17)
    cast("chrysaora_fuscescens","L",4,-1.03,-31.12,3.33,2.31,.23,1.85,.76,.01,1.73,1.08)
    cast("phacellophora_camtschatica","L",5,3.2,-31.24,5.35,1.6,.15,1.22,.64,.08,1.26,1.)
    cast("aequorea_victoria","L",12,1.96,-32.61,5.57,1.93,.19,1.39,.66,-.02,2.71,1.13)
    for j in range(21):
        k=choose(["aurelia_aurita","aequorea_victoria","aurelia_aurita","chrysaora_fuscescens","phacellophora_camtschatica"])
        angle=j*2.399
        r=rr(5.,18.1)
        cast(k,"L",gen.randrange(3,11),r*math.cos(angle),rr(-41.3,-24.1),r*math.sin(angle)+2.,rr(1.9,3.4),rr(.11,.21),rr(0,6.28),rr(.49,.76),rr(-1.,1.),rr(1.16,2.56))
    cast("stygiomedusa_gigantea","O",1,-4.1,-180.2,5.39,2.85,.2,-1.61,.84,.09,1.,1.08)
    cast("tiburonia_granrojo","O",2,6.9,-184.35,6.46,3.1,.18,-1.31)
    cast("madai","R",15,4.26,-16.09,15.64,5.87,.61,-1.35,.73,.084,.97)
    for key,row in rows.items():
        for zone in row["sites"]:
            if zone not in stations:continue
            if any(q['zone']==zone and q['k']==key for q in groups):continue
            px,pz,radius=stations[zone]
            kind=row['style']
            n,r,v,y=traits[kind]
            size=row["length"]
            open_water=zone in "JKP"
            for i in range(35):
                a=rr(.0,math.tau)
                dist=radius*rr(.08,.53 if open_water else .46)
                x=px+math.cos(a)*dist;z=pz+math.sin(a)*dist
                if zone=="R" and abs(x-px)<12 and abs(z-pz)<9:continue
                high=float(f.sample(x,z,clearance))
                if high>max(-1.56,-size-.8):continue
                if zone=='O' and dist<8.:continue
                if not open_water and size>.69 and high>-4.3:continue
                break
            height=high+y*rr(.59,1.38)
            if open_water:height=rr(-18.,-3.5)
            elif zone=='L':height=rr(-43.2,-18.3)
            elif zone=='O':height=high+rr(1.2,7.9)
            if kind=='surface':height=rr(-1.5,-.5)
            if kind=='turtle':height=max(high+1.,rr(-6.4,-2.4))
            if kind=='cetacean':height=rr(-9.3,-3.4)
            height=min(-max(1.,size*.47),max(height,high+.35))
            count=1 if kind in ('cetacean','turtle','giant','solo','ray') else max(1,round(n*rr(.69,1.24)))
            add(key,zone,count,x,height,z,r*rr(.84,1.22),v*rr(.82,1.21),rr(-pi,pi),rr(.51,.86),rr(-pi,pi),rr(.77,1.26),rr(.85,1.09),choose([-1,1]))
    # Long-distance currents. Species lists are selected by depth & proximity.
    for j in range(2171):
        x,z=rr(-708.,708.),rr(-708.,708.)
        if max(abs(x),abs(z))<212.:continue
        center=min(stations,key=lambda k:math.hypot(x-stations[k][0],z-stations[k][1]))
        px,pz,radius=stations[center]
        if math.hypot(x-px,z-pz)<radius*.72:continue
        high=float(f.sample(x,z,clearance))
        if high>-3.2:continue
        if high<-74. and rr(0.,1.)<.16:
            area='H' if high<-133 else 'I'
        elif high<-37.:area=choose('KJFPF')
        else:area=choose('QMNDR') if x>0 else choose('NMDEQ')
        key=choose([k for k,row in rows.items() if area in row['sites'] and row['style'] in ('hunter','solo','shoal','reef','school','pair','giant','hover','cetacean')])
        kind=rows[key]['style'];n,r,v,y=traits[kind];length=rows[key]['length']
        if length>8. and rr(.0,1.)<.9:continue
        count=1 if kind in ('solo','giant','cetacean') else max(1,round(n*rr(.71,1.18)))
        height=rr(-31.,-3.) if area in 'KJFP' else high+y*rr(.51,1.57)
        if kind=='cetacean':height=rr(-13.,-4.)
        add(key,'*',count,x,min(-1.92,height),z,r,v,rr(-pi,pi),rr(.56,.93),rr(-pi,pi),rr(.67,1.33),rr(.86,1.08),choose([-1,1]))
pi=math.pi

