"""Reduce the eroded surface of coast scans and make closed karst outcrops."""
from meshlib import *
from corals import weld,curvature
from PIL import Image
from scipy.spatial import cKDTree
from scipy.ndimage import map_coordinates
import fast_simplification as fs

class External(Glb):
    def __init__(self,file):
        self.file=Path(file)
        self.doc=d=json.loads(self.file.read_text())
        self.data=(self.file.parent/d['buffers'][0]['uri']).read_bytes()
        self.node=d['nodes'][0];self.prim=d['meshes'][0]['primitives'][0];self.attrs=self.prim['attributes']
    def map(self,k):
        mat=self.doc['materials'][0]
        tex=mat['pbrMetallicRoughness']['metallicRoughnessTexture' if k=='ao' else 'baseColorTexture']
        i=self.doc['textures'][tex['index']]['source']
        return np.asarray(Image.open(self.file.parent/self.doc['images'][i]['uri']))
def sample(data,uv):
    x=(uv[:,0]*(data.shape[1]-1)).astype('i4')%data.shape[1]; y=(uv[:,1]*(data.shape[0]-1)).astype('i4')%data.shape[0]
    return data[y,x,:3].astype('f4')/255
def scan(f):
    g=External(f)
    v=g.get("POSITION");t=g.get('indices');uv=g.get('TEXCOORD_0')
    v-=(v.min(0)+v.max(0))*.5;v/=np.max(np.ptp(v,axis=0));v[:,1]-=v[:,1].min()
    v,t,ix=weld(v,t)
    src=v.copy()
    col=np.column_stack([sample(g.map('diff'),uv[ix]),sample(g.map('ao'),uv[ix])[:,0]])
    target={'coastal_cliff_01':148000,'coast_land_rocks_02':86000,'coast_rocks_05':58000,'boulder_01':24000}[f.stem]
    v,t=fs.simplify(v,t,target_count=target,agg=7.0)
    d,j=cKDTree(src).query(v,k=5)
    w=1/np.maximum(d,.00024)**2
    color=np.sum(col[j]*w[:,:,None],axis=1)/w.sum(1)[:,None]
    n=normal(v,t)
    print(f.stem,len(t), np.round(np.ptp(v,0),3),np.round(np.mean(color,0),2))
    mesh('r_'+f.stem,v,t,n,col=color)
def karst(i):
    rng=np.random.default_rng(39+i)
    noise=rng.normal(size=(80,80,80)).astype('f4')
    def n3(v,f):return map_coordinates(noise, v.T*f+21,order=3,mode='wrap')
    a,t,uv=sphere(112,78)
    p=rng.uniform(2.4,4.6)
    extra=np.clip(a[:,1]+.8,0,1)
    x=a/np.sum(np.abs(a)**p,axis=1)[:,None]**(1/p)
    x[:,0]+=x[:,1]*rng.uniform(-.35,.35)
    x[:,2]+=x[:,1]*rng.uniform(-.32,.32)
    x*=np.array([1,rng.uniform(.46,1.16),rng.uniform(.66,1.15)])
    d=n3(x,.9)*.115 +n3(x,2.3)*.065+n3(x,5.8)*.037+n3(x,12.6)*.024+n3(x,19)*.015
    d+=np.sin(x[:,1]*18+x[:,2]*1.9+n3(x,1.1)*.95)*.027
    v=x*(1+d[:,None])
    v-=np.mean(v,axis=0)
    v/=np.max(np.ptp(v,axis=0))
    v,t,_=weld(v,t)
    n=normal(v,t)
    h=v[:,1]
    g=n3(v,2.0)*.034+n3(v,6.)*.03+.415+np.clip(h,-.4,.4)*.13
    color=np.column_stack((g*1.06,g,g*.84,np.clip(curvature(v,n)*.95+.37,.14,1)))
    mesh('r_crag%d'%i,v,t,n,col=color)
if __name__=='__main__':
    for i in range(8):karst(i)
    for f in sorted((SRC/'ph').glob('*/*.gltf')):scan(f)

