"""Prepare the CC0 glTF fish for the Pelagia swimming shader."""
from meshlib import *
from collections import Counter
def process(src):
    g=Glb(src)
    k=src.stem
    attr=g.node['extras']['swim']
    v=g.get('POSITION')/attr['length']; n=g.get('NORMAL')
    t=g.get('indices'); uv=g.get('TEXCOORD_0')
    f=g.get('_FIN')
    p=g.get('_PIV')[:,[0,2,1]]/attr['length'];p[:,2]*=-1
    if k=='lophius_piscatorius':attr['flat']=True
    if attr.get('flat'):
        # Bring the pigmented flank up on bottom dwellers.
        v=v[:,[0,2,1]]; v[:,2]*=-1
        n=n[:,[0,2,1]]; n[:,2]*=-1
        p=p[:,[0,2,1]]; p[:,2]*=-1
    # Encode fin group, weight and axis in compact GPU streams. The extra
    # axis retains full floating-point precision in UV2.
    col=np.clip(np.column_stack([f[:,0]/16,f[:,1],p[:,1]+.5,f[:,2]]),0,1)
    uv2=p[:,[0,2]]
    mesh('f_'+k,v,t,n,uv,col,uv2)
    (ASSETS/'fauna'/(k+'.webp')).write_bytes(g.texture(0))
    return {'key':k,'length':round(attr['length'],3),'frequency':attr['freq'],'amp':attr['amp'],'wave':attr['lambda'],'flat':bool(attr.get('flat')),'source':('nachat' if 'nachat' in str(src) else 'world'),'bounds':np.round(np.ptp(v,axis=0),3).tolist()}

def build():
    rows=[]
    files=sorted((SRC/'nachat'/'fish').rglob('*.glb'))+sorted((SRC/'fish').glob('*.glb'))
    for src in files:
        if len(sys.argv)>1 and src.stem not in sys.argv[1:]:continue
        row=process(src);rows.append(row)
    if len(sys.argv)==1:
        json_file(SRC/'prepared_fish.json',{row['key']:row for row in rows})
    print('Prepared',len(rows),Counter(row['source'] for row in rows))

if __name__=='__main__':build()

