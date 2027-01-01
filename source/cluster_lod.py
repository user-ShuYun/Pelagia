"""Extra, bounded-cost lower meshes for instanced reefs. Mesh LOD alone uses
the AABB of the entire instance batch, so long-distance groups use these."""
from meshlib import *
from scipy.spatial import cKDTree
import fast_simplification as fs
from corals import weld
def readpm(path):
    raw=path.read_bytes()
    nv,ni,flags,_=struct.unpack_from('<4I',raw)
    k=16;ar=[]
    for idx,c in enumerate([3,3,2,4,2]):
        if flags&(1<<idx):
            ar.append(np.frombuffer(raw,'<f4',nv*c,offset=k).reshape(nv,c))
            k+=nv*c*4
        else:ar.append(None)
    t=np.frombuffer(raw,'<i4',ni,offset=k).reshape(-1,3)[:,[0,2,1]]
    return *ar,t

def convert(f):
    if f.stem.startswith(('c_fan','c_kelp','c_soft')):return
    orig,n0,uv,col,uv2,t=readpm(f)
    if f.stem.startswith(('c_grass','c_urchin','c_star')):return
    kd=cKDTree(orig)
    v,t,ix=weld(orig,t)
    rock=f.stem.startswith('r_')
    large=f.stem.startswith(('r_arch','r_coast'))
    start=len(t)
    for level,goal in enumerate([3300,830,214] if not rock else ([14200,4180,956] if large else [2050,440,122])):
        if goal>start*.8:continue
        out,tri=fs.simplify(v,t,target_count=goal,agg=7)
        if len(tri)<8:continue
        d,j=kd.query(out,k=3);w=1/np.maximum(d,.0001)**2
        w/=np.maximum(w.sum(1)[:,None],.00001)
        idx=j[:,0]
        def remap(ar):
            return (ar[j]*w[:,:,None]).sum(1) if ar is not None else None
        nn=unit(remap(n0)+.47*normal(out,tri))
        mesh('lod%d_'%(level+1)+f.stem,out,tri,nn,uv[idx] if uv is not None else None,remap(col),remap(uv2),False)
if __name__=='__main__':
    for f in sorted(STAGE.glob('[cr]_*.pm')):
        if sys.argv[1:] and f.stem not in sys.argv[1:]:continue
        convert(f)
    print('Distant clusters ready')
