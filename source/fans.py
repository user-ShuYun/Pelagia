"""Gorgonian shapes using space-colonization in a narrow undulating sheet.
Successive branching favours the prevailing flow and accretes at growing tips."""
from benthos import *
from scipy.spatial import cKDTree
from collections import defaultdict

def gorgonian(i):
    rng=np.random.default_rng(365+i*405)
    # The rim is lobed and tilted by growth in a current.
    pts=rng.random((20800,2))*[1.24,.89]-[.62,.02]
    u,v=pts.T
    r=np.hypot(u/.60,(v-.50)/.389)
    angle=np.arctan2(v-.50,u)
    edge=.89+.066*sin(angle*4+i)+.035*sin(angle*17.+2*i)+.075*sin(angle*8)+.022*sin(angle*37.)
    mask=(r<edge)&(v>np.abs(u)*.43+.118+.04*cos(u*24))&(v>.07)
    pts=pts[mask]
    node=[np.array([0.,-.027]),np.array([.006,.08])]
    parents=[-1,0]
    directions=[np.array([0.,1.]),np.array([0.,1.])]
    leaves=defaultdict(list)
    leaves[0]=[1]
    # Pre-grow the principal ribs. Auxiliary growing tips compete for light.
    for j,alpha in enumerate([-.98,-.52,.0,.43,1.02]):
        parent=1
        for k in range(9):
            a=alpha+rng.normal()*.11
            d=np.array([sin(a),cos(a)])
            end=node[parent]+.018*d
            leaves[parent].append(len(node));parents.append(parent)
            parent=len(node);node.append(end);directions.append(d)
    for step in range(78):
        if len(pts)<3:break
        tree=cKDTree(node)
        dist,j=tree.query(pts)
        keep=dist>.012
        j=j[keep];pts=pts[keep];dist=dist[keep]
        end=pts-np.asarray(node)[j]
        vec=unit(end)*np.exp(-dist[:,None]*14.)
        vv=np.zeros((len(node),2));np.add.at(vv,j,vec)
        selected=np.where((length(vv)>.14))[0]
        d=unit(unit(vv[selected])+np.array(directions)[selected]*.43+rng.normal(size=(len(selected),2))*.13)
        growth=np.array(node)[selected]+.0143*d
        space=tree.query(growth)[0]
        done=0
        for par,target,vel,s in zip(selected,growth,d,space):
            if s<.0095 or len(leaves[par])>=3:continue
            if target[1]<.105 or target[1]<.067+.43*abs(target[0]):continue
            leaves[par].append(len(node))
            parents.append(par)
            node.append(target);directions.append(vel);done+=1
        if not done:break
    pts=np.array(node)
    x,y=pts.T
    z=.034*sin(x*14+y*3.+i)*sin(4*y)+.032*cos(y*11.+16*x+i)+.023*sin(8*x+y*9)+rng.normal(size=len(pts))*.0028
    z+=.02*sin(y*21.-x*7.)
    pts=concat(x+y*.065,y,z)
    weight=np.ones(len(pts))
    for k in range(len(pts)-1,0,-1):
        weight[parents[k]]+=weight[k]
    radius=np.maximum(.0020,(weight/weight[0])**.31*.032)
    radius+=.0005*rng.random(len(radius))
    print('nodes',len(node))
    for lod in range(4):
        b=Growth()
        threshold=[1,4,17,48][lod]
        for k in range(len(pts)):
            if k==0 or weight[k]<threshold:continue
            # Collapse chains into single tubes and close the transition seams.
            if len(leaves[k])==1 and weight[leaves[k][0]]>=threshold:continue
            ids=[k,parents[k]]
            while ids[-1]!=0 and len(leaves[ids[-1]])==1:ids.append(parents[ids[-1]])
            ids=ids[::-1]
            if lod>=1:ids=[ids[0]]+ids[1:-1:lod+1]+[ids[-1]]
            q=pts[ids].copy()
            r=radius[ids]*(1.+lod*.25)
            q[0]-=unit(q[1]-q[0])*min(.006,r[0]*.66)
            q[-1]+=unit(q[-1]-q[-2])*min(.003,r[-1]*.62)
            h=np.clip(q[:,1]/.83,0,1)
            c=concat(.54+.37*h,.59+h*.2,h,.78)
            b.tube(q,r,5 if lod==0 else 3,c)
            if lod==0 and weight[k]<=2 and rng.random()<.65:
                b.ellipsoid(q[-1],[.0033,.0048,.0033],[.94,.85,.96,.72],5,3)
        b.finish(('' if not lod else 'lod%d_'%lod)+'c_fan'+str(i),lod==0)
if __name__=='__main__':
    for i in [0,1]:gorgonian(i)

