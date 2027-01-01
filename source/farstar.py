"""Build the stranded 30m survey launch Far Star, in ship-local coordinates.
Forward is +Z. The steel hull, open stairwell, bridge, bent hand rails, cables,
corrosion & biological encrustation have physical depth. Collision is authored
alongside the deck form rather than derived from a convex hull of the cabin.
"""
from sculpt import *
random.seed(771236)
S=Form()
fixtures=[]
reefs=[]
# 0 dark shell plating, 1 oxidized rail, 2 pale bridge, 3 teak, 4 dark
# recesses, 5 pipe, 6 pitted iron, 7 faded orange, 8 rope, 9 oyster, 10 glass,
# 11 faded numbers, 12 propeller bronze, 13 corrosion cavities
def block(c,d,k=1,coll=False,tilt=None):
    S.block(c,d,style(k),tilt,coll)
def pipe(a,b,r,k=1,m=8,cap=False):
    if np.linalg.norm(A(a)-A(b))>.0001:S.rod(a,b,r,style(k),m,cap)
def bell(c,r,k=1):S.ellipsoid(A(c),r,style(k))
def hoop(c,n,r,w,k=1,q=24,seg=6,stretch=1.):
    S.torus(A(c),A(n),r,w,style(k),q,seg,stretch)
def strand(a,b,sag=.67,w=.022,k=8):
    u=np.linspace(0,1,21)[:,None]
    p=A(a)*(1-u)+A(b)*u-sag*Y*4*u*(1-u)+.27*X*np.sin(u*pi)
    S.tube(p,w,style(k),6)
def encrust(p,normal,size=.6,i=0):
    reefs.append([*p,*normal,float(size),i,rr(-pi,pi)])
beam=PchipInterpolator([-14.8,-14.6,-14.1,-13,-11,-8,0,4,7,10,12,14,15.6],[.10,1.5,2.29,2.99,3.48,3.81,4.11,4.,3.61,2.81,1.98,.93,.037])
def sheer(z):return .924*np.clip((z-4.)/11.6,0.,1.)**2+.33*np.clip((-z-10.)/5.,0.,1.)**2
def deck(z,x=0):return sheer(z)-.076*(np.minimum(1.,np.abs(x)/beam(z)))**2
def plating(z,t,d=1):
    # A rounded bilge, a long keel and a pronounced flare at the stem.
    r=t**.84
    y=(-5.65+(5.65+sheer(z))*t)
    x=beam(z)*np.sin((r**.66)*1.35)*1.025
    x*=1-.49*(1-t)*np.clip((z-5.)/10.,0.,1.)
    y-=.077*(x/beam(z))**2
    dz=(1.-t)*(1.46*np.clip((-z-9.)/6.,0.,1.)**2-2.54*np.clip((z-5.)/11.,0.,1.)**1.4)
    return np.stack([d*x,y,z+dz],axis=-1)
def shell():
    z=np.linspace(-14.8,15.6,239)
    # Cambered deck. Destruction and joints remain visible in silhouette.
    u=np.linspace(-1.,1.,33)
    x=beam(z)[:,None]*u
    y=deck(z[:,None],x)
    p=np.stack([x,y,np.broadcast_to(z[:,None],x.shape)],axis=-1)
    S.surface(p,style(3),True,st=p[:,:,[0,2]])
    for s in [-1,1]:
        zz,t=np.meshgrid(z,np.linspace(.0,1.,25),indexing='ij')
        q=plating(zz,t,s)
        S.surface(q,style(0),s<0,st=q[:,:,[2,1]])
        # Whaling strakes and worn rim iron
        for fract,r in [(1.,.115),(.925,.048),(.587,.066)]:
            q=plating(z,np.full_like(z,fract),s)
            S.tube(q,r,style(1),9)
        # Ribs, rivet strips, and stressed welding at 1m intervals
        for tip in np.arange(-14.,15.4,1.38):
            t=np.linspace(.08,1.,17)
            rib=plating(np.full_like(t,tip),t,s)
            S.tube(rib,.018,style(6),6)
        # Piercing eyes, rimmed in old bronze
        for zz in [-10.26,-7.42,-4.66,-1.93,.85,3.64,6.45,8.96]:
            c=plating(zz,.79,s)
            n=unit(A([float(s),-.056,-float(beam(zz,1))]))
            pipe(c-n*.062,c+n*.091,.275,1,28,True)
            hoop(c+n*.09,n,.229,.047,12)
            pipe(c+n*.096,c+n*.110,.197,4,26,True)
            a,b,_=orient(n)
            for i in range(8):
                h=i*pi*.25
                cc=c+n*.12+(a*np.cos(h)+b*np.sin(h))*.23
                bell(cc,.022,1)
        # The bent forecastle rails open up on the side facing the sandbar.
        pair=[]
        for zz in np.linspace(-14.2,15.3,24):
            height=1.+rr(-.024,.024)
            b=plating(zz,1.,s)
            b[0]*=.966
            lean=X*s*.047
            if -5.1<zz<-2. and s==1:lean=X*rr(.6,1.1);height*=.42
            if 7.3<zz<9.1 and s==-1:lean=-X*.72;height*=.63
            if (zz>10 and zz<12 and s==1) or (zz<-12.95 and s==-1):
                pair=[];continue
            p=b+Y*height+lean
            pipe(b,p,.034)
            pipe(b-Y*.02,b+Y*.14,.071,6,10,True)
            if len(pair):
                for h,r in [(1.,.044),(.52,.025)]:
                    old=lerp(pair[0],pair[1],h);new=lerp(b,p,h)
                    pipe(old,new,r)
            pair=[b,p]
        for zz in [-12.,-10.,-7.,1.2,5.8,8.2,11.2]:
            c=A([s*(beam(zz)-.46),float(sheer(zz)),zz])
            block(c,[.42,.086,.81],1)
            for offset in [-.22,.22]:
                p=c+Z*offset
                pipe(p,p+Y*.26,.104,6,14)
                pipe(p+Y*.23,p+Y*.31,.14,1,14,True)
        # Fouling colonies attached directly to the hull.
        for j in range(92):
            zz=rr(-13.8,14.6);k=rr(.38,1.)
            p=plating(zz,k,s)
            n=unit(A([s,rr(.04,.55),-float(beam(zz,1))]))
            if j%2:encrust(p,n,rr(.12,.57),pick([0,1,2,4,5]))
            for a in range(random.randrange(2,8)):
                centre=p+Y*rr(-.16,.15)+Z*rr(-.17,.17)
                r=rr(.027,.108)
                S.ellipsoid(centre,[r*.6,r,r*.81],style(9),6,4)
        for j in range(28):
            zz=rr(-14.,14.)
            p=plating(zz,1.,s)
            encrust(p,Y,rr(.16,.66),pick([0,2,3,4]))
    for z0 in (-14.8,15.6):
        ts=np.linspace(0,1,25)
        a=plating(z0+0*ts,ts,-1)
        b=plating(z0+0*ts,ts,1)
        S.surface(np.stack([a,b],axis=1),style(0),z0<0.)
    for z0 in np.linspace(-14.1,14.85,39):
        # The hull width tapers into the keel.
        for yy,h,sz in [(-.75,1.5,.955),(-2.43,1.86,.81),(-4.4,2.1,.60)]:
            S.boxes.append([0.,yy+float(sheer(z0)),z0,sz*float(beam(z0)),h*.5,.46])
    # Twin windlasses and chain locker
    for s in [-1,1]:
        c=A([s*.736,.46,10.96])
        pipe(c,c+Y*.72,.25,5,18,True)
        for v in [.04,.61]:pipe(c+Y*v,c+Y*(v+.09),.35,6,18,True)
        for j in range(4):hoop(c+Y*(.25+j*.07),Y,.259,.034,8)
        for i in range(21):
            z=11.08+i*.17
            x=s*(.37+.47*np.sin(.21*i))
            p=A([x,deck(z,x)+.076+.11*np.sin(.19*i),z])
            hoop(p,Y if i%2 else X,.079,.025,6,10,5,1.28)
    # An old anchor hanging on one side
    c=plating(13.29,.79,1)
    c+=X*.33
    hoop(c,X,.284,.078,6)
    pipe(c+Y*.32,c-Y*1.53,.117,6,12,True)
    pipe(c+Z*.78,c-Z*.78,.083,1)
    for s in [-1,1]:
        S.tube([c-Y*1.53,c-Y*1.50+Z*s*.47,c-Y*1.23+Z*s*.81,c-Y*.865+Z*s*.976],[.11,.115,.168,.018],style(1),9)
def rail(a,b,count=6,height=1.04,missing=()):
    a=A(a);b=A(b)
    prev=None
    for i in range(count+1):
        if i in missing:
            prev=None;continue
        p=lerp(a,b,i/count)
        q=p+Y*height
        pipe(p,q,.033,1)
        if prev is not None:
            for h,r in [(height,.037),(height*.45,.023)]:pipe(p+Y*h,prev+Y*h,r,1)
        prev=p
def ladder(a,b,w=.56,normal=Z):
    a=A(a);b=A(b)
    side=unit(np.cross(Y,normal))
    for s in [-1,1]:pipe(a+side*s*w/2,b+side*s*w/2,.038,5)
    n=math.ceil(np.linalg.norm(b-a)/.306)
    for u in np.linspace(.03,1.,n):
        c=lerp(a,b,u)
        pipe(c-side*w/2,c+side*w/2,.027,1)
def cabin():
    # Lower lab, 7.8m long, central companionway. Two doors to swim through.
    for s in [-1,1]:
        x=s*2.64
        for h,d in [(.45,.98),(2.464,.49)]:
            block([x,h,-.98],[.144,d,8.36],2,True)
        for z in np.linspace(-5.1,3.12,7):
            block([x,1.628,z],[.145,1.51,.245],2,True)
            pipe(A([x,1.026,z])+X*s*.14,A([x,2.23,z])+X*s*.14,.045,5)
        block([x+s*.013,.847,-.95],[.15,.18,8.34],7)
        for z in [-5.08,3.13]:
            block([s*1.69,1.31,z],[1.96,2.78,.174],2,True)
            p=A([s*1.63,1.652,z+(.115 if z>0 else -.115)])
            n=Z*np.sign(z)
            hoop(p,n,.325,.06,6,32)
            pipe(p,p+n*.023,.29,4,30,True)
            block([s*.71,1.28,z],[.16,2.66,.27],5)
        block([s*2.24,.62,-2.1],[.64,1.23,4.93],5,True)
        block([s*2.24,1.281,-2.1],[.75,.1,4.95],3)
        for i in range(14):
            z=rr(-4.78,.42)
            r=rr(.075,.16)
            pipe([s*2.18,1.311,z],[s*2.18,rr(1.42,1.67),z],r,pick([1,12,5]),9,True)
            if i%3==0:encrust([s*2.1,1.31,z],Y,rr(.16,.64),2)
    for zz in [-5.08,3.13]:block([0,2.487,zz],[1.44,.46,.20],2,True)
    block([0,2.807,-.97],[6.41,.252,9.37],2,True)
    for j in range(5):
        z=-4.7+j*1.75
        block([0,2.53,z],[5.32,.34,.14],1)
    # Wheelhouse
    for s in [-1,1]:
        block([0,3.507,-.72+s*2.32],[4.39,1.18,.15],2,True)
        for x in [-2.12,-1.42,-.706,0,.706,1.42,2.12]:
            a=A([x,4.08,-.72+s*2.32])
            pipe(a,a+Y*1.46+Z*s*.22,.065,5)
        block([0,4.08,-.72+s*2.34],[4.43,.11,.24],1)
        block([0,5.441,-.72+s*2.55],[4.53,.31,.162],2)
        block([s*2.12,3.514,.102],[.15,1.2,3.08],2,True)
        block([s*2.12,3.514,-2.93],[.15,1.2,.45],2,True)
        for z in [-3.01,-2.64,-1.38,-.43,.53,1.56]:
            pipe([s*2.12,4.08 if z>-1.37 else 2.9,z],[s*2.12,5.5,z],.067,1)
        rail([s*3.,2.896,-5.46],[s*3.,2.896,3.46],7,missing=[5] if s==1 else [])
        block([s*3.17,2.796,-.97],[.111,.176,9.39],7)
        for i in range(10):
            p=A([s*3.04,2.9,rr(-5.46,3.46)])
            encrust(p,Y,rr(.24,.8),pick([0,1,2,3,4]))
        for z in [3.14,-5.08]:
            pipe([s*2.995,0,z],[s*2.995,2.79,z],.071,1)
    rail([-3.,2.89,3.581],[1.81,2.89,3.581],5)
    rail([-3.,2.89,-5.54],[3.,2.89,-5.54],6)
    ladder([2.238,.02,4.21],[2.238,3.5,3.77],.69,Z)
    ladder([-1.45,2.93,-3.52],[-1.45,6.08,-3.53],.54,-Z)
    block([0,5.673,-.72],[5.13,.184,5.66],2,True)
    block([0,5.542,-.72],[5.0,.111,5.57],1)
    for i in range(38):
        x,z=rr(-2.45,2.45),rr(-3.44,2.01)
        encrust([x,5.752,z],Y,rr(.132,.72),pick([0,0,2,3,4,5]))
    # Instrument console, compass rose and ship's wheel
    block([0,3.42,1.015],[3.43,1.02,.66],5,True)
    block([0,3.974,1.011],[3.54,.096,.73],3)
    for x in [-1.4,-.89,.8,1.23]:
        p=A([x,4.05,1.05])
        pipe(p,p+Y*.23,.137,6,18,True)
        bell(p+Y*.173,[.14,.122,.14],10)
    c=A([0.,3.89,.36])
    pipe(c,c+Z*.39,.123,12,14,True)
    hoop(c,Z,.45,.035,12,36)
    for a in np.linspace(0,TAU,8,endpoint=False):
        p=c+X*np.cos(a)*.566+Y*np.sin(a)*.566
        pipe(c,p,.026,12)
        bell(p,.047,3)


def topsides():
    # Torn mainmast, direction finder, two yards, angled wire stays
    base=A([.03,5.72,-1.44])
    m=unit(A([-.32,1.,-.071]))
    fore=A([0.,.135,6.8]);f=unit(A([-.046,1.,-.132]))
    end=base+m*6.76
    for p,q,r in [(base,end,.134),(fore,fore+f*7.72,.152)]:
        pipe(p,q,[r,r*.54],1,14,True)
        pipe(p,p+Y*.35,r*1.84,5,14,True)
        axis=q-p
        w=unit(np.cross(axis,Z))
        q0=p+axis*.651
        for v,span in [(.651,2.62),(.878,1.43)]:
            u=p+axis*v
            for side in [-1,1]:
                v1=u+w*side*span
                pipe(u,v1,.067,1,9,True)
                pipe(u+axis*.105,v1,.016,8,6)
                pipe(u-axis*.094,u+w*side*.656,.047,5)
                c=v1
                pipe(c,c+Y*.245,.081,5,12)
                pipe(c+Y*.171,c+Y*.35,.097,10,12,True)
                if v==.651:
                    a=plating(11.86 if p[1]<1 else -10.66,1.,side)
                    strand(v1,a,.65+rr(-.2,.21),.017)
            if p[1]>1:strand(u,fore+f*7.65,.86,.017)
        for j in range(6):
            c=p+axis*(.85+.026*j)+X*rr(-.295,.31)
            pipe(c,c+unit(q-p)*rr(.25,1.08),.019,1,5)
        for side in [-1,1]:
            a=plating(7.34 if p[1]<1. else -4.18,1.,side)
            strand(q0,a,.48,.025)
    hoop(base+m*3.48,Z,.517,.039,12,32)
    pipe(base+m*2.94,base+m*4.04,.043,6)
    # Exhaust trunk, cap and air horns
    for i in [-1,1]:
        a=A([i*1.14,2.92,-4.178])
        pipe(a,a+Y*3.74-Z*.41,.452,7,24,True)
        pipe(a+Y*3.27-Z*.36,a+Y*4.02-Z*.44,.469,1,24,True)
        c=a+Y*4.03-Z*.44
        pipe(c,c+Y*.024,.42,4,21,True)
        hoop(c,Y,.44,.061,6)
        for q in [1.,1.85,2.1]:hoop(a+Y*q-Z*q*.11,Y,.459,.062,5)
        S.boxes.append([a[0],4.75,-4.364,.45,1.95,.47])
        encrust(c+.28*X,Y,.41,5)
        pipe(a+X*i*.734,a+X*i*.734+Y*2.11,.135,1,14)
        S.tube([a+X*i*.734+Y*2.09,a+X*i*.734+Y*2.34,a+X*i*.734+Y*2.54+Z*.23,a+X*i*.734+Y*2.56+Z*.42],[.136,.136,.183,.26],style(2),14)
    # Stern A-frame and suspended boom with a hanging snatch block
    for s in [-1,1]:
        p=A([s*2.4,.02,-10.76])
        pipe(p,p+Y*.46,.33,6,16,True)
        pipe(p,p+Y*4.249-Z*1.46-X*.37*s,.14,1,10)
        pipe(p+Z*2.,p+Y*2.7-Z*.86-X*.236*s,.1)
        strand(base+m*4.36,p+Y*4.249-Z*1.46-X*.37*s,.44,.018)
    pipe([-2.03,4.26,-12.22],[2.03,4.26,-12.22],.189,1,12,True)
    pipe([0.,4.26,-12.22],[.3,2.62,-12.38],.029,8,6)
    hoop([.3,2.43,-12.38],Z,.21,.048,12,16)
    # Cargo hatches and wooden cases on the aft deck
    for z in [-7.6,-10.5,5.25]:
        w=2.81 if z<0 else 2.4
        h=2.2 if z<0 else 1.75
        block([0,.196,z],[w,.467,h],1,True)
        block([0,.447,z],[w+.19,.071,h+.14],3)
        for y in [-.36,0,.36]:
            block([0,.492,z+y*h],[w+.11,.071,.071],5)
        for x in [-1,1]:
            hoop([x*w*.381,.535,z],Z,.101,.019,1,13)
    for j in range(12):
        s=pick([-1,1])
        z=rr(-13.47,-6.67)
        a=A([s*rr(1.73,2.82),.391,z])
        bias=rot(rr(-.52,.52))
        block(a,[.71,.77,.81],3,True,bias)
        for k in [-1,1]:
            block(a+bias[:,0]*k*.309,[.078,.822,.855],6,False,bias)
        if rr(0,1)>.52:encrust(a+.386*Y,Y,rr(.33,.63),pick([0,2,3]))
    for j in range(49):
        x=rr(-2.73,2.73)
        z=rr(-12.67,10.4)
        encrust([x,float(deck(z,x)),z],Y,rr(.19,.88),pick([0,1,2,2,3,5]))
    # Scattered loose plates and bracing leaning from the broken port rail.
    for j in range(8):
        a=A([rr(-3.68,-2.94),rr(.09,.31),rr(-8.,7.1)])
        block(a,[rr(.08,.24),.087,rr(.85,2.73)],pick([1,3,7]),False,rot(rr(-.79,.79))@rot(rr(-.29,.28),X))
def build():
    shell()
    cabin()
    topsides()
    S.finish('farstar')
    json_file(ASSETS/'ocean/farstar.json',dict(boxes=S.boxes,reefs=np.round(reefs,4).tolist(),origin=[-47,-18.81,65],heel=[.045,-.158,-.162]))
if __name__=='__main__':build()

