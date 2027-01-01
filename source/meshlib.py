"""Offline asset pipeline. Inputs in +X forward / Y up, right-handed coordinates.
The staging format is always little-endian with clockwise faces for Godot.
No editor plug-ins or Python are needed to play."""
from pathlib import Path
import numpy as np
import json,struct,sys,math
BASE=Path(__file__).resolve().parents[1]
SRC=BASE/'source'
GAME=BASE/'game'
CHECK=BASE/'checks'
STAGE=BASE/'build'/'meshes'
ASSETS=GAME/'assets'
for d in [STAGE,CHECK,ASSETS/'scans',ASSETS/'fauna',ASSETS/'meshes',ASSETS/'ocean']:
    d.mkdir(exist_ok=True,parents=True)
def unit(v,eps=1e-12):
    return v/np.maximum(eps,np.linalg.norm(v,axis=-1,keepdims=True))

def normal(v,t):
    q=v[t]
    cr=np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0])
    n=np.zeros_like(v,dtype=np.float64)
    for i in range(3):np.add.at(n,t[:,i],cr)
    n=unit(n)
    n[np.linalg.norm(n,axis=1)<.1]=[0,1,0]
    return n.astype('f4')

def mesh(name,v,t,n=None,uv=None,col=None,uv2=None,make_lod=True):
    v=np.asarray(v,dtype='f4')
    t=np.asarray(t,dtype='i4').reshape(-1,3)
    if n is None:n=normal(v,t)
    count=len(v)
    assert count>0 and len(t)>0 and np.min(t)>=0 and np.max(t)<count
    streams=[v,n,uv,col,uv2]
    flags=0
    chunks=[]
    for i,(arr,channels) in enumerate(zip(streams,[3,3,2,4,2])):
        if arr is None:continue
        a=np.asarray(arr,dtype='<f4')
        assert np.isfinite(a).all() and a.shape==(count,channels),(name,i,a.shape)
        flags|=(1<<i)
        chunks.append(a.tobytes())
    chunks.append(t[:,[0,2,1]].astype('<i4').tobytes())
    (STAGE/(name+'.pm')).write_bytes(struct.pack('<4I',count,t.size,flags,int(make_lod))+b''.join(chunks))
    return name

class Glb:
    def __init__(self,file):
        self.file=Path(file)
        b=self.file.read_bytes()
        magic,ver,tot,L,kind=struct.unpack_from('<5I',b,0)
        assert magic==0x46546C67 and ver==2 and tot==len(b)
        self.doc=d=json.loads(b[20:20+L])
        self.data=memoryview(b)[28+L:]
        self.node=d['nodes'][0]
        self.prims=[p for m in d['meshes'] for p in m['primitives']]
        self.prim=self.prims[0]
        self.attrs=self.prim['attributes']
    def get(self,key):
        j=self.prim['indices'] if key=='indices' else self.attrs[key]
        a=self.doc['accessors'][j];v=self.doc['bufferViews'][a['bufferView']]
        n={'VEC4':4,'VEC3':3,'VEC2':2,'SCALAR':1}[a['type']]
        dt=np.dtype({5121:'u1',5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']])
        result=np.ndarray((a['count'],n),dtype=dt,buffer=self.data,offset=v.get('byteOffset',0)+a.get('byteOffset',0),strides=(v.get('byteStride',n*dt.itemsize),dt.itemsize))
        return result.copy() if key!='indices' else result.reshape(-1,3).astype('i4')
    def texture(self,i=0):
        im=self.doc['images'][i]; b=self.doc['bufferViews'][im['bufferView']]
        ofs=b.get('byteOffset',0)
        return self.data[ofs:ofs+b['byteLength']].tobytes()

def sphere(n=32,k=16):
    # Rings around the vertical axis, poles retained for UV seams.
    y,a=np.mgrid[0:k+1,0:n+1]
    b=y/k*np.pi;a=a/n*2*np.pi
    u=np.stack([np.sin(b)*np.cos(a),np.cos(b),np.sin(b)*np.sin(a)],axis=-1).reshape(-1,3)
    return u,grid(n,k,flip=False),np.stack([a.ravel()/(2*np.pi),y.ravel()/k],axis=1)

def grid(w,h,flip=False):
    y,x=np.mgrid[0:h,0:w]
    idx=(y*(w+1)+x).flatten(); right=idx+1;below=idx+w+1
    t=np.stack([idx,right,below,right,below+1,below],axis=-1).reshape(-1,3).astype('i4')
    return t[:,[0,2,1]] if flip else t

def json_file(path,data):
    path.write_text(json.dumps(data,ensure_ascii=False,indent=1),encoding='utf8')

def rgb(hexcolor):
    s=hexcolor.strip('#')
    return np.array([int(s[i:i+2],16)/255 for i in (0,2,4)])

