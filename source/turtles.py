"""Marine turtles: sector-built plastron, a domed, segmented carapace,
beak, supraorbital shelves, rear paddles, foreflippers with shoulder pivots."""
from nekton import *
from mammals import save
import nekton as N
turtles={
    30:('chelonia_mydas','Green sea turtle'),
    31:('eretmochelys_imbricata','Hawksbill sea turtle'),
    32:('caretta_caretta','Loggerhead sea turtle'),
    33:('dermochelys_coriacea','Leatherback sea turtle')
}
def domed_shell(s):
    leather=s==33
    hawk=s==31
    angle,t=np.meshgrid(np.linspace(0,TAU,137),np.linspace(.003,pi*.5,61))
    r=np.sin(t)
    u=r*np.cos(angle)
    v=r*np.sin(angle)
    w=(.249 if leather else (.263 if hawk else .289))
    height=.176 if leather else .164
    x=-.087+u*.373
    width=w*(1.+.127*u-.054*u*u)
    z=v*width
    y=height*np.cos(t)**1.31+.022-.054*r*r-.02*v*v
    if hawk:
        rim=np.maximum(.0,-u)*np.maximum(.0,r-.56)*np.sin(26.*angle)
        x+=.035*rim*np.cos(angle)
        z+=.033*rim*np.sin(angle)
    if leather:
        rib=(v/(np.sqrt(np.clip(1.-u*u,.0001,1.))))*3.56
        y+=.018*np.maximum(.0,np.cos(TAU*rib))**2.5*np.cos(t)**.56
    y+=.007*np.sin(angle*12.)*r**5
    p=np.stack([x,y,z],axis=-1)
    st=np.stack([u,v],axis=-1)
    N.m.surface(p,marks(13,r,.83),st=st,close=True)
    # Dark scalloped rim and separate plastron.
    rim=p[-1]
    stroke(rim,.0092 if not leather else .0078,15,.44,9)
    under=np.stack([x,-.044-.083*np.cos(t)**1.41,z],axis=-1)
    N.m.surface(under,marks(14,r,.2),True,st=st,close=True)
    N.m.surface(np.stack([rim,under[-1]],axis=0),marks(15,.51,.64),True,close=True)
    if not leather:
        # Marginal plates with individual lobes run round the outer rim.
        for i in range(26):
            j=round(i*136/26)
            a=p[-19:,j,:]
            stroke(a,.00174,15,.11,5)
        for k in range(1,5):
            u0=-.861+.349*k
            for sign in [-1,1]:
                v0=np.linspace(.0,.318,13)
                u1=u0-(.078-.078*abs(u0))*np.cos(v0*pi/.54)
                r=np.sqrt(u1*u1+v0*v0)
                x0=-.087+u1*.373
                y0=height*(1-r*r)**.655+.023-.054*r*r-.02*v0*v0
                z0=v0*w*(1.+.127*u1-.054*u1*u1)
                stroke(np.stack([x0,y0,z0*sign],axis=-1),.0022,15,.3,5)
def front_flippers(s):
    scale=1.28 if s==33 else 1.
    for sign in [-1.,1.]:
        joint=[.158,-.049,.179*sign]
        foil([(.0,.214,.112,-.049,.115*sign,.046),(.18,.266,.123,-.046,.226*sign,.042),(.38,.251,.124,-.062,.329*sign*scale,.032),(.67,.223,.105,-.096,.438*sign*scale,.017),(.84,.132,.053,-.129,.527*sign*scale,.013),(.951,.047,.006,-.135,.563*sign*scale,.0067),(1.,-.014,-.022,-.143,.579*sign*scale,.0014)],4,28,22,joint)
        foil([(.0,-.235,-.414,-.057,.116*sign,.046),(.38,-.275,-.461,-.071,.178*sign,.028),(.58,-.334,-.488,-.079,.207*sign,.021),(.87,-.385,-.467,-.078,.233*sign,.014),(1.,-.441,-.46,-.082,.247*sign,.003)],3,18,14)
def head(s):
    broad=1.223 if s==32 else (.92 if s==31 else 1.)
    hook=.032 if s==31 else .012
    scale=.87 if s==33 else 1.
    st=[(0.,.008,.006,.042-hook),(.018,.035,.028,.059-hook),(.046,.068,.052,.056),(.079,.08,.071,.056),(.133,.08,.069,.048),(.166,.062,.064,.031),(.204,.064,.059,.009),(.24,.078,.064,-.004),(.308,.109,.081,-.014)]
    st=A(st);st[:,1]*=broad*scale;st[:,2]*=broad*scale
    b=Body(st,s,47,44).loft()
    for side in [-1,1]:
        p=b.side(.069,.271,side)
        eye(p,[.49,.19,side],.0182*broad,.78)
        t=np.linspace(.0,1.,21)
        u=t*.105
        v=-.49+.51*np.exp(-t*5.)+.16*t**4
        line=b.side(u,v,side)
        stroke(line,.00217,9,.1,6)
        stroke(line-.0035*Y,.00281,8,.9,5)
        nose=b.side(.018,.683,side)
        organ(5,nose,[.0062,.0038,.0051],.36,rot(side*.24,X),mesh_res=9)
        for j in range(4):
            angle=np.linspace(-.79,.83,19)
            p=b.side(.163+.019*j+.0145*angle**2,angle,side)
            stroke(p,.00357,0,.27,5)
    # Short tail
    stroke([[-.345,-.074,0],[-.443,-.09,0],[-.502,-.092,.012]],[.029,.023,.001],0,.41,11,True)
def build():
    for i,name in turtles.items():
        start()
        domed_shell(i)
        front_flippers(i)
        head(i)
        finish(*name,.277 if i==33 else .414,.73,1.38,True,i)
    save()
if __name__=='__main__':build()

