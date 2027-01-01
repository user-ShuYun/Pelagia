"""Recover coral micro-relief from dry museum specimens and build a welded,
multi-resolution mesh. Pigmentation is assigned by each living colony at runtime."""
from meshlib import *
from scipy.spatial import cKDTree
from scipy.spatial.transform import Rotation
from scipy.ndimage import map_coordinates
import fast_simplification as fs
import io
from PIL import Image

# Museum axes vary between scans. These offsets keep growth tips above the base.
rotations={7:(0,0,0),27:(0,0,0),76:(0,0,0),86:(90,0,0),105:(0,0,0)}
def get_ao(g,uv):
    mat=g.doc['materials'][0]
    idx=mat['occlusionTexture']['index']
    ix=g.doc['textures'][idx]['source']
    data=np.asarray(Image.open(io.BytesIO(g.texture(ix))),dtype=np.float32)
    if data.ndim==3:data=data[...,0]
    return np.clip(map_coordinates(data, [uv[:,1]*(data.shape[0]-1),uv[:,0]*(data.shape[1]-1)], order=1,mode='nearest')/255,.04,1)
def weld(v,t):
    pts,ix,ri=np.unique(np.round(v,6),axis=0,return_index=True,return_inverse=True)
    faces=ri.ravel()[t].astype(np.int32)
    mask=(faces[:,0]!=faces[:,1])&(faces[:,1]!=faces[:,2])&(faces[:,0]!=faces[:,2])
    return v[ix].astype('f8'),faces[mask],ix
def curvature(v,n):
    kd=cKDTree(v)
    _,i=kd.query(v,k=20)
    d=np.mean(v[i],1)-v
    return np.clip(-np.sum(n*d,axis=1)/np.maximum(1e-6,np.linalg.norm(v[i[:,-1]]-v,axis=1)) * 1.95+.48,0,1)
def convert(path):
    g=Glb(path)
    key=int(path.stem)
    v=g.get("POSITION");n=g.get("NORMAL"); t=g.get('indices')
    ao=get_ao(g,g.get('TEXCOORD_0'))
    v=Rotation.from_euler('xyz',rotations.get(key,(0,0,0)),degrees=True).apply(v)
    v-=(v.min(0)+v.max(0))*.5
    v/=np.max(np.ptp(v,axis=0))
    v[:,1]-=v[:,1].min()
    src=v.copy()
    v,t,ix=weld(v,t)
    ratio=38000 if key in [7,10,13,15,20,22,53,58,61,120] else 23500
    if len(t)>ratio:
        v,t=fs.simplify(v,t,target_count=ratio,agg=7.0)
    crop={10:.265,15:.31,35:.235,53:.24,120:.245,121:.32}.get(key,0)
    if crop:
        # Remove pedestal geometry rather than merely burying scanned bases.
        t=t[np.min(v[t][:,:,1],axis=1)>v[:,1].max()*crop]
        keep,index=np.unique(t.ravel(),return_inverse=True)
        v=v[keep]; t=index.reshape(-1,3)
        offset=v[:,1].min()
        v[:,1]-=offset
        src[:,1]-=offset
    n=normal(v,t)
    dist,c=cKDTree(src).query(v,k=5)
    w=1/np.maximum(dist,.0015)**2
    a=(w*ao[c]).sum(1)/w.sum(1)
    h=np.clip(v[:,1]/np.ptp(v[:,1]),0,1)
    bend=curvature(v,n)
    col=np.stack([a,bend,h,np.ones_like(a)],axis=1)
    name=mesh('c_'+path.stem,v,t,n,col=col)
    return [name,len(t),*np.round(np.ptp(v,axis=0),3),round(float(np.mean(a)),2)]
if __name__=='__main__':
    for path in sorted((SRC/'coral').glob('*.glb')):
        if sys.argv[1:] and path.stem not in sys.argv[1:]: continue
        print(*convert(path))

