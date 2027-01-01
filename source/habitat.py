"""A purpose-built submerged observatory. The main transit lock is flooded,
with clear swimming access fore and aft. All coordinates are in metres."""
from sculpt import *
from scipy.interpolate import CubicSpline
random.seed(3412)
m=Form()
lights=[]
origin=A([-243.,-21.5,472.])
# enamel, navy steel, safety orange, structural metal, silver, pressure glass,
# warm light, aqua light, hazard stripes, display, warning beacon, black, chart
def tag(k):return style(k,rr(.83,1.),rr(.07,.95),rr(.11,.97))
def light(p,r=3.4,e=3.1,c="ffbb77"):
    lights.append([*p,c,e,r])
def box(c,size,k=0,solid=False,R=None):
    m.block(c,size,tag(k),basis=R,solid=solid)
def hit(c,size):
    m.boxes.append([*c,*(A(size)*.5)])
def cyl(a,b,r,k=3,n=16,solid=False):
    m.rod(A(a),A(b),r,tag(k),n)
    if solid:hit((A(a)+A(b))*.5,abs(A(b)-A(a))+r*1.7)
def ring(p,n,r,a,k=3,N=36):
    m.torus(A(p),n,r,a,tag(k),N,8)
def shell(p,r,k=0,n=26,R=None):
    m.ellipsoid(A(p),r,tag(k),n,n//2,basis=R)
def cable(path,r,k=3,n=6,count=23):
    u=np.linspace(0.,1.,len(path))
    m.tube(CubicSpline(u,path)(np.linspace(0.,1.,count)),r,tag(k),n,True)
def band(p,axis,r,w,k=4,n=48):
    cyl(p-axis*w*.5,p+axis*w*.5,r,k,n)
def bolts(p,n,r,a=.033,count=16,k=4):
    u,v,_=orient(n)
    for theta in np.arange(count)*TAU/count:
        q=p+r*(u*math.sin(theta)+v*math.cos(theta))
        cyl(q,q+n*a*.8,a,k,6)
def post(x,z,h,r=.271):
    p=X*x+Z*z
    cyl(p-Y*.48,p+Y*.39,r*1.88,1,20)
    cyl(p+Y*.29,p+Y*.43,r*1.99,4,20)
    cyl(p+Y*.43,p+Y*h,r,3,18)
    for d in [.56,h-.15]:
        cyl(p+Y*(d-.09),p+Y*(d+.09),r*1.33,2,18)
    hit(p+Y*h*.5,[r*2,h,r*2])
def rail(a,b):
    a=A(a);b=A(b)
    for v in np.linspace(0.,1.,math.ceil(np.linalg.norm(b-a)/1.23)+1):
        p=lerp(a,b,v)
        cyl(p,p+Y*.94,.029,4,8)
        cyl(p,p+Y*.126,.054,1,8)
    cyl(a+Y*.93,b+Y*.93,.035,2,10)
    cyl(a+Y*.48,b+Y*.48,.024,4,8)
def port(p,n,r,screen=5):
    cyl(p-n*.11,p+n*.037,r*1.19,1,36)
    cyl(p+n*.04,p+n*.068,r*1.117,4,36)
    cyl(p+n*.058,p+n*.094,r,screen,36)
    ring(p+n*.10,n,r,.036,3,36)
    bolts(p+n*.071,n,r*1.054,.018,16)
def pillar():
    # A circular panoramic telescope wheel above the flooded laboratory.
    c=Y*6.67
    profiles=[(-1.28,3.17,1),(-1.1,3.59,0),(-.81,3.72,2),(-.69,3.74,3),(-.61,3.61,5),(.69,3.52,1),(.76,3.82,0),(.98,3.79,2),(1.14,3.67,0),(1.44,3.24,0),(1.65,2.38,1),(1.78,1.21,1),(1.8,.71,4)]
    for (h1,r1,k),(h2,r2,_) in zip(profiles,profiles[1:]):
        m.tube([c+Y*h1,c+Y*h2],[r1,r2],tag(k),80,k in [1,5])
    for j in range(26):
        angle=j*TAU/26.
        t=rot(angle)@Z
        cyl(c+t*3.64-Y*.73,c+t*3.515+Y*.72,.065,1,8)
        box(c+t*3.258+Y*1.32,[.04,.035,.91],3,False,rot(angle)@rot(.48,X))
        if j%2:box(c+t*3.68-Y*.653,[.564,.063,.15],7,False,rot(angle))
    for h,r,kind in [(-1.07,3.61,4),(-.85,3.71,1),(-.633,3.645,4),(.71,3.556,7),(.84,3.82,4),(1.18,3.63,3),(1.44,3.25,1)]:
        ring(c+Y*h,Y,r,.045,kind,80)
    shell(c+Y*1.65,[1.23,.49,1.23],0)
    hit(c,[6.33,2.77,6.19])
    hit(c,[7.31,2.18,3.51])
    hit(c,[3.51,2.18,7.31])
    # Instruments, multibeam transducers, surface telemetry mast
    for ix,pos in enumerate([A([-1.41,8.28,-.36]),A([1.63,8.19,.76]),A([.62,8.44,-1.46])]):
        h=[3.8,2.3,1.74][ix]
        cyl(pos-Y*.35,pos+Y*h,.059,4,10)
        cyl(pos-Y*.24,pos+Y*.6,.13,3,16)
        cyl(pos+Y*.138,pos+Y*.49,.156,2,16)
        for dh in np.arange(.89,h,.46):
            cyl(pos+Y*dh,pos+Y*(dh+.051),.093,1,10)
        ring(pos+Y*h*.73,Y,.29,.019,4,24)
        if ix==0:
            for t in [1.81,2.41,2.97]:
                q=pos+Y*t
                a=.75-t*.157
                cyl(q-X*a,q+X*a,.027,4,9)
                for s in [-1,1]:cyl(q+X*s*a,q+X*s*a+Y*.23,.021,1,8)
            cyl(pos+Y*h,pos+Y*(h+.161),.08,10,16)
        else:
            shell(pos+Y*h,[.316,.394,.316],0)
            band(pos+Y*h,Y,.317,.072,2)
        hit(pos+Y*h*.39,[.21,h,.21])
def airlock():
    # Fore and aft portals share an open floor. Inside, racks leave a clear
    # 2.9 m lane. Horizontal cylinders carry dry spaces over the lock.
    p=Y*3.842
    h=3.842
    box([0.,2.252,0.],[7.98,.342,9.43],3,True)
    box([0.,2.403,0.],[7.84,.059,9.35],1)
    box([0.,5.376,0.],[4.41,.348,6.85],0,True)
    for i in range(-7,8):
        box([0.,2.439,i*.631],[2.664,.016,.023],4)
    for s in [-1,1]:
        box([s*1.243,2.449,0.],[.068,.014,9.4],2)
        box([s*1.87,h,0],[.463,3.02,7.08],1,True)
        for j in [-3.,-1.5,0.,1.5,3.]:
            box([s*1.61,h,j],[.167,2.67,.17],0)
            box([s*1.63,5.02,j],[.327,.19,.252],2)
        for j in [-2.25,-.75,.75,2.25]:
            q=A([s*1.596,h,j])
            box(q,[.21,1.719,1.306],3)
            box(q-X*s*.124,[.066,.876,1.14],11)
            box(q-X*s*.161,[.016,.755,1.03],9)
            box(q-X*s*.141-Y*.53,[.332,.071,1.22],4,True)
            for k in range(9):
                box(q-X*s*.239-Y*.475+Z*(k-4)*.12,[.054,.044,.069],pick([2,11,7,10]))
            for k in [-.49,.49]:
                box(q-X*s*.124+Y*.64+Z*k,[.061,.26,.068],7)
            for k in range(5):
                box(q-X*s*.139-Y*(.856+.043*k),[.043,.027,.61],1)
        for j in range(4):
            x=s*(.52+j*.22)
            cyl([x,5.021,-3.61],[x,5.021,3.61],.066,[4,2,4,1][j],12)
        for j in [-2.24,0.,2.24]:
            box([s*.331,5.146,j],[.127,.089,1.091],6)
        # Pressure lock frames, open enough to fly straight through.
        q=p+Z*s*3.596
        for d,r,a,k in [(-.141,1.361,.244,3),(.05,1.492,.164,0),(.109,1.39,.101,2),(.24,1.309,.083,1),(.223,1.273,.036,7)]:
            ring(q+Z*s*d,Z,r,a,k,56)
        for side in [-1,1]:
            box(q+X*side*1.864,[.748,2.934,.56],0,True)
            box(q+X*side*1.934+Z*s*.291,[.421,1.464,.052],1)
            for y in [-.56,.56]:
                box(q+X*side*1.925+Z*s*.333+Y*y,[.101,.29,.073],7)
            box(q+X*side*2.141+Z*s*.316,[.145,2.78,.066],2)
        bolts(q+Z*s*.191,Z*s,1.521,.052,32)
        box(q+Y*1.377,[3.34,.46,.52],1)
        box(q+Y*1.309,[2.53,.15,.51],1,True)
        box(q-Y*1.31,[2.56,.28,.48],1,True)
        # Short rectangular hit strips approximate the curved portal rim
        for t in [-1,1]:
            for u in [-1,1]:
                for i in range(4):
                    cy=.255*i+.216
                    left=math.sqrt(1.53-cy*cy)
                    hit(q+X*u*(left+1.61)*.5+Y*cy*t,[1.61-left,.263,.58])
        light(q+Z*s*.43+Y*.17,3.2,2.29,"67eaff")
        rail([s*3.74,2.43,4.62],[s*3.74,2.43,-4.62])
        for d in [-1,1]:
            rail([s*3.74,2.43,d*4.57],[s*1.57,2.43,d*4.57])
            post(s*3.41,d*3.94,2.25)
            cyl([s*3.45,2.27,d*4.69],[s*1.64,2.27,d*4.69],.041,6)
    light([0.,4.19,.04],3.04,.481,"ffb377")
    light([0.,1.39,2.78],5.53,3.61,"64eaff")
    light([0.,1.39,-2.78],5.53,3.61,"64eaff")
def wings():
    for s in [-1,1]:
        c=A([s*7.29,4.087,-.32 if s<0 else -1.76])
        t=s*X
        # Bellows, service piping, and the bridge to each sealed dry lab.
        link=A([s*3.6,4.15,-.72])
        band(link,X,1.216,3.58,1)
        hit(link,[3.6,2.22,2.22])
        for j in range(17):
            p=link+t*(j-8)*.219
            ring(p,X,1.218,.065,0 if j%8==0 else 4,36)
        for j in range(3):
            q=link+Z*(1.39+.168*j)-Y*(.54+.15*j)
            cyl(q-X*1.85,q+X*1.85,.069,[2,4,1][j],10)
        if s<0:
            # Closed research module, longitudinal axis points to the viewer
            band(c,Z,2.04,8.64,0,64)
            hit(c,[3.58,3.65,8.84])
            hit(c,[4.09,2.16,8.84])
            hit(c,[2.91,4.07,8.84])
            for j in [-1,1]:
                q=c+Z*j*4.3
                shell(q,[2.038,2.038,.92],0,48)
                hit(q+Z*j*.44,[3.276,3.251,.813])
                ring(q,Z,2.026,.078,1,64)
                band(q-Z*j*.24,Z,2.055,.343,2)
                port(q+Z*j*.81,Z*j,1.12,5)
                ring(q+Z*j*.914,Z,1.166,.025,7,60)
                for ix in [-1,1]:
                    v=q+X*ix*1.48-Y*.57+Z*j*.57
                    shell(v,.13,6,16)
                    cyl(v-Z*j*.36,v,.16,3,14)
                    light(v+Z*j*.37,4.31,2.31,"ffd693")
            for z in [-3.45,-1.716,0.,1.716,3.45]:
                q=c+Z*z
                ring(q,Z,2.043,.073,1,56)
                ring(q+Z*.092,Z,2.041,.047,4,56)
            for ix in [-1,1]:
                for iy in [-1,1]:
                    p=c+X*ix*1.304+Y*iy*1.69
                    cyl(p-Z*4.016,p+Z*4.016,.097,4,12)
                for iz in [-1,1]:
                    post(c[0]+ix*1.166,c[2]+iz*3.49,2.816,.295)
                    cyl(c+X*ix*1.16+Z*iz*3.48-3.42*Y,c+X*ix*1.16+Z*iz*1.51-1.71*Y,.085,3,10)
                for z in [-2.56,-.863,.863,2.56]:
                    port(c+X*ix*1.995+Z*z,X*ix,.475)
            for iz in [-1,1]:
                q=c+Y*2.042+Z*iz*2.4
                band(q,Y,.83,.22,1)
                ring(q+.131*Y,Y,.74,.071,2)
                bolts(q+.1*Y,Y,.566,.041)
                shell(q+Y*.1,[.576,.21,.576],0)
            for j in range(6):
                q=c+Y*2.14+Z*(j-2.5)*.237
                box(q,[1.11,.164,.186],3)
            for j in range(5):
                cable([c+Y*1.75+X*1.117+Z*j*.093,[-5.,6.71,j*.093],[-3.72,6.11,j*.141],[-2.65,5.29,.557+j*.129]],.043,[3,1,2,4,1][j])
        else:
            # A two-deck watch cabin atop a cylindrical foundation.
            for y,r,d,k in [(-1.73,2.213,1.06,1),(-1.25,2.337,.26,2),(-.42,2.251,1.482,0),(.497,2.282,.41,1),(1.41,2.175,1.634,5),(2.317,2.36,.288,0),(2.53,2.227,.193,2)]:
                band(c+Y*y,Y,r,d,k,64)
            for j in range(15):
                v=rot(j*TAU/15.)@Z
                cyl(c+v*2.171+Y*.47,c+v*2.171+Y*2.219,.054,1,10)
                if j%3==0:port(c+v*2.218-Y*.389,v,.453)
            shell(c+Y*2.556,[2.226,.773,2.225],0,42)
            ring(c+Y*.706,Y,2.185,.037,7,56)
            for d in [1.,-1.]:
                for j in [-1,1]:post(c[0]+j*1.291,c[2]+d*1.34,2.041,.231)
            hit(c+Y*.426,[3.861,5.417,3.956])
            hit(c+Y*.426,[4.456,4.81,2.396])
            hit(c+Y*.426,[2.396,4.81,4.456])
            for j in range(3):
                q=c+Y*3.05+X*(j-1)*.516
                cyl(q,q+Y*.776,.127,1,12)
                band(q+Y*.766,Y,.145,.199,4)
                band(q+Y*.888,Y,.11,.128,10)
            # Descent ladder and hanging instrument cage
            for t0 in [-1,1]:
                cyl(c+X*t0*.324+Z*2.58-3.41*Y,c+X*t0*.324+Z*2.58+.81*Y,.036,4,8)
            for y in np.arange(-3.39,.81,.292):
                q=c+Y*y+Z*2.58
                cyl(q-X*.363,q+X*.363,.035,2 if y>0 else 4,8)
            hit(c+Z*2.56-Y*1.27,[.743,4.1,.088])
    for s in [-1,1]:
        for j in range(4):
            cable([[s*1.46,2.2,-2-j*.119],[s*2.67,.536,-2.51-j*.171],[s*3.85,.21,-3.1-j*.131],[s*6.85,.151,-5.-j*.11],[s*9.451,.311,-6.471-j*.202],[s*14.71,-.066,-8.452-j*.21],[s*17.113,-.452,-11.72-j*.121]],.052,[1,3,1,2][j])
def submersible():
    # A three-seat yellow observation sub secured to a work platform.
    c=A([6.911,3.73,4.33])
    q=c-Y*1.537
    box(q,[5.88,.264,5.612],1,True)
    for i in range(22):
        box(q+Z*(i-10.5)*.247+Y*.145,[5.81,.061,.224],3)
    for t in [-1,1]:
        box(q+Z*t*2.79,[5.91,.239,.145],8)
        for s in [-1,1]:
            post(q[0]+s*2.446,q[2]+t*2.326,2.121,.183)
            box(q+X*s*2.58+Z*t*2.58+Y*.321,[.21,.491,.211],1)
            box(q+X*s*2.58+Z*t*2.58+Y*.61,[.143,.188,.143],7)
        rail(q+Z*t*2.544+X*2.78+Y*.12,q+Z*t*1.243+X*2.78+Y*.12)
    box(q-X*3.241,[1.664,.321,1.752],3,True)
    light(q+Y*.75+Z*2.91,5.81,2.41,"ffc06e")
    # Titanium crew sphere and large acrylic viewing dome.
    band(c,Z,1.011,2.13,13)
    shell(c-Z*1.051,[1.011,1.011,.917],13,36)
    shell(c+Z*.916,[1.02,1.017,1.001],5,46)
    hit(c,[2.05,2.056,3.1])
    hit(c+Z*1.34,[1.42,1.42,.997])
    ring(c-Z*.829,Z,1.008,.063,3,52)
    ring(c+Z*.92,Z,1.035,.097,1,52)
    ring(c+Z*1.16,Z,.991,.061,13,52)
    bolts(c+Z*1.021,Z,1.041,.025,37)
    cyl(c+Y*.871,c+Y*1.271,.537,1,30)
    cyl(c+Y*1.268,c+Y*1.341,.59,13,30)
    ring(c+Y*1.371,Y,.435,.036,4)
    cyl(c+Y*.62-Z*.63,c+Y*1.737-Z*.63,.056,3)
    shell(c+Y*1.761-Z*.63,.091,10,12)
    for t in [-1,1]:
        v=c+X*t*1.019
        shell(v-Y*.41-Z*.246,[.391,.299,1.52],13,28)
        cyl(v-Y*1.196-Z*1.62,v-Y*1.196+Z*1.556,.099,3)
        for s in [-1,1]:
            u=v+Z*s*1.11
            cyl(u-Y*1.213,u-X*t*.236-Y*.319,.077,1)
            a=v+Z*s*.716
            cyl(a-X*t*.39,a+X*t*.266,.211,4)
            cyl(a+X*t*.222,a+X*t*.411,.29,1)
            ring(a+X*t*.414,X,.29,.032,13,24)
            for j in range(5):
                pos=a+X*t*.416
                cyl(pos,pos+rot(j*1.257,X)@Y*.252,.031,3,6)
        p=v-Y*.343+Z*1.234
        cyl(p-Z*.34,p,.162,3)
        cyl(p,p+Z*.06,.132,6)
        # Folding articulated manipulator arm
        a=p-Y*.316
        for pt in [p+Z*.316-Y*.724,p+X*t*.271+Z*.671-Y*.452,p+Z*1.197-Y*.621]:
            cyl(a,pt,.057,4)
            shell(a,.11,13,14)
            a=pt
        for side in [-1,1]:
            b=a+X*side*.14+Z*.136
            cyl(a,b,.035,1,9)
            cyl(b,b+Z*.163-X*.061*side,.028,1,9)
        hit(v-Y*.426,[.711,1.368,2.411])
def instrument():
    for i in range(4):
        p=A([-3.221,2.484,.054+(i-1.5)*.388])
        cyl(p+Y*.092,p+Y*1.811,.173,4)
        for dy in [.17,.51,1.31,1.714]:band(p+Y*dy,Y,.191,.063,1)
        shell(p+Y*1.807,[.176,.141,.176],2)
        cyl(p+Y*1.917,p+Y*2.064,.042,3)
        ring(p+Y*2.066,Y,.083,.014,2,12)
    hit([-3.22,3.463,.054],[.393,2.11,1.45])
    for j in range(5):
        x=-11.751+j*.759
        z=1.11+j*.84
        p=A([x,.48,z])
        box(p,[.643,.798,.717],0,True)
        for a in [-1,1]:
            box(p+X*.234*a,[.053,.838,.756],1)
            box(p+Y*.301*a,[.671,.069,.738],2)
        box(p+Z*.362,[.311,.236,.021],3)
def build():
    pillar();airlock();wings();submersible();instrument()
    m.finish("habitat")
    json_file(ASSETS/'ocean/habitat.json',dict(base=origin.tolist(),boxes=np.round(m.boxes,4).tolist(),lamps=lights))
if __name__=="__main__":build()
