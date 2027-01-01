"""Add the second set of fish after baking the original schools.
Preserve the original 300 trajectories and random seeds at every station."""
from offshore import Offshore,stations as far
from meshlib import *
import random
def distribute(groups,records,localmap,local,stations,traits):
    atlas=Offshore()
    heights=np.fromfile(ASSETS/'ocean/clearance.pdat','f4').reshape(atlas.h.shape)
    rng=random.Random(64571283)
    rr=rng.uniform
    sites=dict(stations);sites.update(far)
    counts={}
    def height(x,z):
        if max(abs(x),abs(z))<255.:return float(local.sample(x,z,localmap))
        return float(atlas.sample(x,z,heights))
    for key,row in records.items():
        pose=row['style']
        length=row['length']
        animals,r,speed,h=traits[pose]
        if pose=='hover' and length<.155:
            h=.29;r=.67;speed=.099
        if key.startswith(('mullus_','mulloidichthys_','upeneus_','parupeneus_')):
            h=.68;speed*=.72
        if pose=='hunter':speed*=.88
        for zone in row['sites']:
            cx,cz,radius=sites[zone]
            ocean=zone in 'FGKJP'
            for cycle in range(3):
                rank=counts.get(zone,0)
                counts[zone]=rank+1
                trial=[]
                for it in range(26):
                    angle=(rank+3*it)*2.399963+rr(-.71,.71)
                    dist=rr(6.,16.8) if not cycle else rr(radius*.81,radius*2.12)
                    if ocean and not cycle:dist=rr(9.,21.)
                    x=cx+math.cos(angle)*dist;z=cz+math.sin(angle)*dist
                    floor=height(x,z)
                    if zone=='R' and (abs(x-cx)<12.7 and abs(z-cz)<11.):continue
                    if zone=='D' and (abs(x-cx)<6.4 and abs(z-cz)<14.7):continue
                    if zone=='A' and abs(x)<5.8:continue
                    if floor>-2.:continue
                    if not ocean and floor<(-18. if not cycle else -36.):continue
                    if floor< -53. and not ocean:continue
                    diff=abs(floor+9.)*.14 if not ocean else .0
                    if h<1.:
                        diff+=abs(floor-height(x+r,z))+abs(floor-height(x,z-r))
                    trial.append((rr(.0,2.4)+diff,x,z,floor))
                if not trial:
                    if cycle:continue
                    x=cx+5.;z=cz+7.;floor=height(x,z)
                else:_,x,z,floor=min(trial)
                depth=floor+h*rr(.81,1.1)
                if ocean:depth=max(floor+1.03,rr(-15.,-4.16))
                depth=min(-1.17,depth)
                count=max(1,round(animals*rr(.62,1.1)))
                if pose in ['solo','pair']:count=1 if pose=='solo' else 2
                # Each school owns an independent speed, ellipse and phase.
                groups.append(dict(k=key,zone=zone if not cycle else '*',count=count,at=[round(x,3),round(depth,3),round(z,3)],r=round(r*rr(.67,1.14),3),v=round(speed*rr(.87,1.07),3),angle=round(rr(-math.pi,math.pi),4),ratio=round(rr(.5,.89),3),az=round(rr(-math.pi,math.pi),3),spread=round(rr(.911,1.33),3),size=round(rr(.87,1.074),3),flow=rng.choice([-1,1]),show=0))
