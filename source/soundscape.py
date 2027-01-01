"""Pelagia score and hydrophone ambience, synthesized specifically for the game.
All music, creature calls, bubble resonances and interface sounds are created
here from phase oscillators and filtered noise, without sampled recordings.
Stereo streams stay compressed in the build.  Rates are independent of FPS.
"""
from meshlib import ASSETS
from scipy import signal
import numpy as np
import subprocess,shutil,math
from pathlib import Path
import sys
F=32000
D=ASSETS/'audio';D.mkdir(exist_ok=True)
rng=np.random.default_rng(242297)
rr=rng.uniform
TAU=2*np.pi
def T(length):
    return np.arange(round(length*F),dtype=np.float32)/F
def blank(length):return np.zeros((round(length*F),2),np.float32)
def filterband(s,lo,hi,power=2):
    sos=signal.butter(power,[lo,hi],btype='band',fs=F,output='sos')
    return signal.sosfilt(sos,s,axis=0).astype('f4')
def band(t,lo,hi):
    s=filterband(rng.standard_normal(len(t)+2048),lo,hi)[2048:]
    return s/np.maximum(.000001,s.std())
def note(n):return 440*2**((n-69)/12)
def env(t,d,a,r):return np.minimum(1.,np.maximum(0.,np.minimum(t/a,(d-t)/r)))**1.38
def gain(t,d,a,r):return -np.expm1(-t/a)*np.exp(-t/r)*np.minimum(1.,(d-t)/(.12*d))
def add(o,tm,v,p=0,w=1.):
    if v.ndim==1:
        v=v[:,None]*np.sqrt([.5-.5*p,.5+.5*p]).astype('f4')
    k=round(tm*F)%len(o)
    n=min(len(o)-k,len(v))
    o[k:k+n]+=v[:n]*w
    if n<len(v):o[:len(v)-n]+=v[n:]*w
def air(s,wet=.44,lifespan=2.3,scatter=1.):
    # Interleaved decorrelated early bounces and a progressively darker tail
    tm=T(lifespan)
    out=s.copy()*(1.-wet*.66)
    for ch in range(2):
        unit=band(tm,140,4750)*np.exp(-tm*7./lifespan)
        unit+=band(tm,70,1350)*np.exp(-tm*5./lifespan)*.84
        unit*=np.minimum(1.,np.maximum(0.,(tm-.021)/.083))
        unit/=np.sqrt((unit*unit).sum())
        for i in range(18):unit[round(F*rr(.037,.189))]+=rr(-.24,.24)*scatter
        v=signal.oaconvolve(s[:,ch]*.73+s[:,1-ch]*.27,unit)
        out[:,ch]+=v[:len(s)]*wet
        out[:len(v)-len(s),ch]+=v[len(s):]*wet
    return out
def output(name,s,level=.72,rms=None):
    s=filterband(s,28.,10700.,2)
    if rms:s*=min(rms/np.std(s),level/(np.max(abs(s))+.00001))
    else:s*=level/(np.max(abs(s))+.00001)
    # For long streaming backgrounds the signal wraps naturally across the seam.
    file=D/(name+'.pdat')
    data=subprocess.check_output([shutil.which('ffmpeg'),'-y','-v','error','-f','f32le','-ar',str(F),'-ac','2','-i','pipe:0','-c:a','libvorbis','-q:a','6','-f','ogg','pipe:1'],input=s.astype('<f4').tobytes())
    file.write_bytes(data)
    print(f'{name:10s} {len(s)/F:6.2f}s rms={20*np.log10(np.std(s)):6.1f}dB peak={20*np.log10(np.max(abs(s))):6.1f}dB {len(data)//1024:5d}KiB')
def noise_loop(length,lo,hi,pan):
    t=T(length)
    ramp=1.2
    v=band(T(length+ramp),lo,hi)
    cross=T(ramp)/ramp
    v[:len(cross)]=v[:len(cross)]*cross+v[len(t):]*(1.-cross)
    x=rr(0,1)*TAU
    arr=v[:len(t)]*(.69+.13*np.sin(t*TAU*round(length/7)/length+x)+.095*np.sin(t*TAU*round(length/3.7)/length+x*3))
    return arr
def bubble(f,life=.12,bend=.42):
    t=T(life)
    wave=np.sin(TAU*f*t*(1.+bend*t/life)+.38*np.sin(TAU*f*2*t)*np.exp(-t/.009))
    return wave*gain(t,life,.0019,life*.173)
def whale(life,f0,f1):
    t=T(life)
    vibrato=np.sin(TAU*t*rr(3.2,5.6))
    ft=f0+(f1-f0)*(.5-.5*np.cos(t/life*np.pi))+.095*f0*np.sin(TAU*t*.17)+vibrato*f0*.005+band(t,13,91)*.23
    ph=np.cumsum(ft,dtype=np.float64)*TAU/F
    tone=np.sin(ph)*.92+np.sin(ph*2.)*.32+np.sin(ph*3.)*(.091+.04*vibrato)+np.sin(ph*.5)*.16+band(t,110,369)*.061
    return tone*env(t,life,.29*life,.45*life)*(.77+.18*np.sin(t*3))
def waters():
    for i,(name,length) in enumerate([('water',60.),('abyss',58.),('swim',14.),('spring',25.)]):
        s=blank(length)
        values=[[(61,202,.7),(125,730,.37),(31,114,.49),(460,3680,.068)],[(38,130,.84),(41,85,.6),(88,310,.26),(230,2220,.03)],[(52,190,.73),(78,445,.87),(370,1410,.2),(620,4080,.084)],[(55,151,.83),(110,610,.67),(560,1760,.39),(1900,4400,.16)]][i]
        for lo,hi,w in values:
            for p in [-.79,0,.79]:add(s,0,noise_loop(length,lo,hi,p),p,w)
        for j in range(round(length*[5.4,.44,11.,25.][i])):
            f=rr(340,2290) if i in (0,2) else rr(175,740)
            p=rr(-1,1)
            add(s,rr(0,length),bubble(f,rr(.061,.176),rr(.07,.59)),p,rr(.015,.52))
            if i==0:
                # Brief scattered snaps at the reef
                t=T(.026)
                add(s,rr(0,length),band(t,890,7040)*gain(t,.026,.00026,.002),p,rr(.08,.41))
        if i==0:
            add(s,12.,whale(5.2,147,212),-.53,.11)
            add(s,39.,whale(4.4,103,80),.62,.14)
        if i==1:
            add(s,7.,whale(6.3,118,62),.3,.34)
            add(s,9.8,whale(8.3,201,137),-.4,.16)
            add(s,33.,whale(5.41,172,330),-.43,.14)
            add(s,39.,whale(8.1,93,56),.74,.31)
        output(name,s,.71,.111)
    for i in range(3):
        s=blank(3.52)
        t=T(2.1)
        add(s,.0,band(t,115,694)*gain(t,2.1,.21,.49),.24,.21)
        for j in range(39):
            f=rr(125,1300)
            add(s,rr(.0,1.74)**.86,bubble(f,rr(.077,.24)),rr(-.66,.84),rr(.02,.4)*(1.-f/1900))
        output('breath'+str(i),air(s,.22,.81),.54)
def interfaces():
    for name,notes,length in [
        ('hover',[81],.36),('back',[69,65],.86),('select',[74,81],.81),('switch',[76],.59),
        ('found',[69,76,83],2.36),('complete',[62,69,78,81,88],3.88),('sonar',[85,73],3.86)]:
        sonar=name=='sonar'
        s=blank(length)
        for j,m in enumerate(notes):
            at=(.27 if sonar else length*.067)*j
            d=length*.61
            t=T(d)
            f=note(m)
            if sonar:
                f=986.*(.501 if j else 1.)
                wave=np.sin(TAU*f*t+.26*np.sin(t*6))
            else:wave=np.sin(TAU*f*t)+.17*np.sin(TAU*f*2.005*t)+.16*np.sin(TAU*f*.5*t)
            wave*=gain(t,d,.009 if name=='hover' else .015,.149*d)
            add(s,at,wave,(j-len(notes)/2)*.1,.84**j)
            if sonar:
                for k in range(1,5):add(s,at+k*.28,wave,(-1)**k*.41,.37**k)
        if sonar:
            t=T(1.07);add(s,0,np.sin(TAU*t*(128.-40*t))*gain(t,1.07,.1,.31),0,.73)
        output(name,air(s,.37,min(length*.68,2.44)),.28 if name=='hover' else .54)
    s=blank(.75)
    for tm,f in [(0.,151),(.058,272)]:
        t=T(.16)
        b=band(t,663,4965)*.41+np.sin(t*f*TAU)*1.03+band(t,120,1500)
        add(s,tm,b*gain(t,.16,.001,.013),0,1. if not tm else .76)
    add(s,.033,bubble(520,.13),.03,.51)
    output('click',air(s,.36,.61))
    s=blank(4.)
    t=T(3.)
    add(s,0,(band(t,43,185)+band(t,135,850)*.31)*gain(t,3.,.19,.64),0)
    for j in range(32):add(s,rr(.06,1.7),bubble(rr(250,1350)),rr(-1,1),rr(.11,.74))
    add(s,.095,np.sin(TAU*t*(123.-21*t))*gain(t,3.,.35,.78),0,.37)
    output("dive",air(s,.43,2.4),.63)


# "After the tide": a recurring falling fourth, answered by suspended,
# overlapping bow harmonics. Pitched in D, no hard percussion under the water.
def felt(n,life):
    t=T(life)
    f=note(n)
    phase=t*TAU*f
    q=np.zeros_like(t)
    for k,w,tau in [(1,1.,.249),(2,.41,.18),(3,.14,.102),(4,.059,.087),(5,.012,.055)]:
        ph=phase*k*(1.+.000047*k*k)
        q+=w*(np.sin(ph)+.38*np.sin(ph*1.00102+1.1))*gain(t,life,.006+.002/k,tau*life)
    q+=band(t,231,1580)*.052*gain(t,life,.003,.043)
    return q
def cloud(n,life,mass):
    t=T(life)
    f=note(n)
    q=blank(life)
    for i in range(mass):
        detune=rr(-.0038,.0038)
        tilt=rr(.071,.17)
        ripple=rr(.02,.24)
        phase=t*(TAU*f*(1+detune))+np.sin(TAU*t*tilt+rr(0,TAU))*(.54+ripple)+np.sin(TAU*t*4.8)*.036+rr(0,TAU)
        a=np.sin(phase)+.16*np.sin(phase*2.001)+.049*np.sin(phase*3.+.4)+.024*np.sin(phase*4.01)
        a*=(.91+.09*np.sin(TAU*ripple*t+1.1))*env(t,life,life*rr(.29,.55),life*rr(.35,.55))
        add(q,0,a,rr(-.9,.9),1./math.sqrt(mass))
    return q
def score():
    # Bass, three upper voices, and sparse piano answers on a 7.5 s bar.
    bars=[
        (38,(50,57,64,66),[(.03,81),(.24,76),(.69,74)]),
        (35,(47,54,62,69),[(.13,78),(.49,73)]),
        (31,(50,57,59,66),[(.04,71),(.49,74),(.76,69)]),
        (33,(52,57,62,64),[(.34,76)]),
        (38,(50,54,61,64),[(.05,78),(.29,74),(.65,69)]),
        (30,(45,54,61,69),[(.14,76),(.49,73),(.78,69)]),
        (31,(43,50,59,62),[(.10,67),(.57,74)]),
        (33,(45,52,59,64),[]),
        (35,(47,54,62,66),[(.36,78),(.66,81),(.8,85)]),
        (38,(50,57,61,66),[(.22,83),(.54,78)]),
        (40,(52,59,62,69),[(.03,76),(.27,71),(.55,69)]),
        (31,(50,57,59,66),[(.19,74),(.65,76)]),
        (35,(47,54,62,69),[(.12,78),(.45,73),(.66,71)]),
        (33,(45,52,61,64),[(.31,76),(.51,78)]),
        (31,(50,55,59,62),[(.0,74),(.24,69),(.65,67)]),
        (31,(43,50,57,64),[]),
        (38,(50,57,64,66),[(.04,69),(.24,64),(.61,62)]),
        (33,(45,52,61,66),[(.02,66),(.37,71),(.67,76)]),
        (35,(47,54,57,62),[(.12,74),(.40,71),(.79,66)]),
        (30,(45,54,61,64),[(.29,69),(.69,73)]),
        (31,(43,50,59,66),[(.17,74),(.61,81)]),
        (40,(47,52,59,62),[(.21,78),(.49,76),(.74,71)]),
        (33,(45,52,59,64),[(.34,69),(.52,64),(.81,71)]),
        (33,(45,52,57,62),[])
    ]
    beat=7.5
    strings=blank(len(bars)*beat)
    keys=np.zeros_like(strings)
    for i,(root,upper,melody) in enumerate(bars):
        at=beat*i
        power=.80+.20*np.sin(.81*i+1)
        add(strings,at-2.2,cloud(root,beat*1.59,3),0,.76*power)
        for j,n in enumerate(upper):
            add(strings,at+rr(-2.91,-1.63),cloud(n,beat*rr(1.54,1.93),4),0,power*(.45-j*.044))
        if i in [4,6,9,12,15,17,19,22]:
            add(strings,at-.5,cloud(upper[2]+12,beat*2.31,4),0,.116)
        for tick,n in melody:
            v=rr(.54,.91)
            k=felt(n,rr(4.77,7.22))
            p=rr(-.29,.29)
            add(keys,at+tick*beat,k,p,v)
            for m in range(1,4):add(keys,at+tick*beat+.729*m,k,(-1)**m*.72,v*.17**m)
        if i%3!=2:
            add(keys,at+rr(-.1,.09),felt(root+12,7.44),-.22,.36)
            add(keys,at+.73,felt(upper[1],5.37),.21,.22)
        print("Bar",i+1)
    out=air(strings,.32,4.5)+air(keys,.56,6.3)*.97
    output('theme',out,.74,.14)

if __name__=='__main__':
    if len(sys.argv)==1 or 'waters' in sys.argv:interfaces();waters()
    if len(sys.argv)==1 or 'music' in sys.argv:score()

