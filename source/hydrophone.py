"""Positional wildlife and exploration Foley for Pelagia. Original synthesis,
not field recordings. All calls are in an audible game mix."""
from soundscape import *
from numpy import exp,sin,cos,pi,interp
def voice(points,life,rough=.011,vibrato=.0):
    t=T(life)
    p=t/life*(len(points)-1)
    i=p.astype(int)
    x=p-i
    s=np.array(points)
    a=s[i];b=s[i+1]
    f=a+(b-a)*x*x*(3.-2.*x)
    f*=1.+rough*band(t,3.3,21)+vibrato*sin(t*TAU*5.7)
    phase=np.cumsum(f,dtype='f8')*TAU/F
    sig=sin(phase)+.23*sin(phase*2+.08*cos(t*17.))+.12*sin(phase*.5)+.11*sin(phase*3+.26*cos(t*4.71))
    return sig*env(t,life,min(.35,life*.27),life*.42)
def emit(name,s,wet=.51,space=2.2,peak=.67):
    q=air(s,wet,space)
    t=T(len(q)/F)
    s=q*env(t,len(q)/F,.035,.28)[:,None]
    output(name,s,peak)
def baleen():
    s=blank(9.42)
    add(s,.06,voice([150,173,202,199,165,137,99],4.24,.0021,.011),.0,.77)
    add(s,4.13,whale(3.03,294,189),.04,.37)
    add(s,4.08,voice([329,381,371,273,219],2.75,.0013,.009),.0,.47)
    add(s,6.42,voice([200,116,89],1.52,.003,.015),.06,.67)
    emit('song_a',s,.62,2.68)
    s=blank(8.86)
    add(s,.0,whale(3.91,133,267),.03,.87)
    add(s,1.74,voice([418,470,529,619,671,664,472],2.63,.0017,.004),.04,.26)
    add(s,4.72,voice([175,201,140,110,91],2.68,.0043,.015),.0,.87)
    emit('song_b',s,.68,3.1)
    s=blank(11.71)
    t=T(9.82)
    tone=voice([53.2,53.7,49.1,48.6,45,44.9,41.3],9.82,.0018,.0)
    add(s,.0,tone*(.79+.14*sin(t*TAU*1.57)+.09*band(t,10,130)),.04,1.)
    add(s,.0,voice([107,108.3,98,96,90,90,82],9.82,.0012),0.,.25)
    emit('low_call',s,.53,3.4)
def clicks(starts,count,spd,loud):
    for start in starts:
        for i in range(count):
            t=T(.043)
            centre=rr(1710,4620)
            strike=band(t,810,6120)*.48+sin(TAU*t*centre)*.33
            add(s,start,strike*gain(t,.043,.00025,.00178),rr(-.13,.13),loud*rr(.6,1.32))
            start+=rr(.033,.06)*spd*(.21+1.-i/count)
def dolphins():
    global s
    s=blank(3.19)
    clicks([.11,.867,1.81],18,1.1,.62)
    add(s,1.19,voice([1697,2089,2066,1578],.51,.003),.0,.068)
    emit('biosonar',s,.42,1.26)
    s=blank(4.2)
    clicks([.62,2.55],14,.86,.35)
    for j,notes in enumerate([[1268,2098,2187,1739,1599],[2068,1947,2744,2630],[1003,1245,1164,2271,2113]]):
        add(s,[.02,1.52,2.34][j],voice(notes,[.74,.29,.93][j],.004,.023),0.,.21)
    emit('whistle',s,.46,1.54,.51)
    s=blank(5.41)
    add(s,.04,voice([625,774,871,764,649,475],1.88,.004,.009),0.,.51)
    add(s,.03,voice([446,509,507,498,407],1.53,.006,.012),.02,.39)
    clicks([1.86],29,1.53,.49)
    add(s,2.44,voice([647,829,907,631,442],1.49,.012,.039),.13,.37)
    emit('orca',s,.59,2.14,.54)
def structures():
    global s
    s=blank(6.84)
    t=T(5.04)
    for j in range(19):
        tm=rr(.14,2.4)
        freq=rr(64,621)/2
        amp=rr(.017,.126)
        tone=sin(t*TAU*freq*(1.+.00031*sin(t*15.+j)))
        add(s,tm,tone*gain(t,5.,.084,rr(.53,1.29)),rr(-.15,.15),amp)
    for j in range(16):
        t=T(.7342)
        add(s,rr(.15,4.13),band(t,54,rr(90,335))*gain(t,.73,.02,.12),0.,rr(.055,.143))
    emit('steel',s,.63,3.2)
    s=blank(4.91)
    t=T(4.19)
    add(s,.06,band(t,83,151)*env(t,4.19,.97,2.36)*(.37+.16*sin(t*39.5)))
    for tm in [1.54,2.21]:
        t=T(1.76)
        add(s,tm,(sin(t*TAU*496)+.62*sin(t*TAU*741))*gain(t,1.76,.013,.41),.01,.14)
    emit('motor',s,.41,2.2)
    s=blank(3.28)
    for j in range(61):
        t=T(.21)
        a=rr(410,1940)
        add(s,rr(.074,2.51),band(t,a,a+rr(750,3910))*gain(t,.21,.00031,.0039),rr(-.47,.47),rr(.046,.28))
    emit('reef_snaps',s,.43,.89)
    s=blank(3.48)
    t=T(2.74)
    add(s,.031,band(t,82,683)*env(t,2.74,.96,1.74)*(.62+.11*sin(t*47)))
    for i in range(95):
        t=T(.31)
        a=rr(183,540)
        add(s,rr(.37,1.87),band(t,a,a+870)*gain(t,.31,.009,.041),rr(-.17,.17),rr(.1,.49))
    emit('swish',s,.28,1.17)
if __name__=="__main__":
    baleen()
    dolphins()
    structures()
