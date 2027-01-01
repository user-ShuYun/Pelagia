"""Retrieve public-domain assets into the source tree. Offline builds do not use this script."""
import concurrent.futures as futures
import json, sys, subprocess, pathlib, re, hashlib
root = pathlib.Path(__file__).parent.resolve()
def get(url, path, checksum=None, size=None):
    dst = root / path
    dst.parent.mkdir(exist_ok=True,parents=True)
    def valid(file):
        if not file.exists() or file.stat().st_size < 30: return False
        if size and file.stat().st_size!=size:return False
        if checksum and hashlib.md5(file.read_bytes()).hexdigest()!=checksum:return False
        if dst.suffix=='.glb' and file.read_bytes()[:4]!=b'glTF':return False
        return True
    if valid(dst):return dst
    tmp=dst.with_suffix(dst.suffix+'.tmp')
    rc = subprocess.run(['curl.exe','--fail','-sSL','--proto','=https','--retry','2','--retry-delay','1','--connect-timeout','12','--max-time','115','-A','PelagiaOceanGame/1.0 (art asset preparation)','-o',str(tmp),url])
    if rc.returncode or not valid(tmp):
        print('Failed:',url,flush=True)
        return None
    tmp.replace(dst)
    print(dst.name,dst.stat().st_size,flush=True)
    return dst

def ph(id):
    js=get('https://api.polyhaven.com/files/'+id,f'ph/{id}.json')
    if not js:return
    d=json.load(js.open())
    for k in ['Diffuse','nor_gl','AO','Displacement']:
        if k not in d: continue
        res = '2k' if k in ('Diffuse','nor_gl') else '1k'
        md=d[k][res]['jpg']
        assert md["url"].startswith("https://dl.polyhaven.org/")
        get(md['url'],f'ph/{id}_{k}.jpg',md.get('md5'),md.get('size'))
def boulder(id):
    js=get('https://api.polyhaven.com/files/'+id,f'ph/{id}.json')
    if not js:return
    d=json.load(js.open())
    gltf=d['gltf']['2k']['gltf']
    def component(md,suffix):
        assert md["url"].startswith("https://dl.polyhaven.org/")
        get(md['url'],f'ph/{id}/{suffix}',md.get('md5'),md.get('size'))
    component(gltf,id+'.gltf')
    for k,m in gltf['include'].items():
        assert '..' not in k and not k.startswith(('/',':'))
        component(m,k)
def hf(repo,path,dst):
    url=f'https://huggingface.co/datasets/{repo}/resolve/main/{path}'
    return get(url,dst)
def fish(name):
    assert re.fullmatch('[a-z_]+',name)
    return hf('rxr1/world-fish-glb',f'engine/{name}/{name}.glb',f'fish/{name}.glb')
def meta():
    hf('rxr1/world-fish-glb','metadata.jsonl','fish/world.jsonl')
    hf('rxr1/world-fish-glb','LICENSES.md','fish/LICENSES.md')
def corals():
    get('https://huggingface.co/api/datasets/rxr1/smithsonian-3d-glb','si.json')
    hf('rxr1/smithsonian-3d-glb','metadata.jsonl','si.jsonl')
def specimens():
    data=[json.loads(s) for s in (root/'si.jsonl').read_text(encoding='utf8').splitlines()]
    coral=[d for d in data if re.search('acropora|coral|porites|pocillopora|tubipora|gorgonia|montipora|lobophyl|mussidae|fungia|millepora|euphyllia|seriatopora|reef|stylophora|platygyra|clam|turtle|sea star|nautilus',d['title'].lower())]
    sel=[2,5,7,10,13,15,20,22,24,27,34,35,37,40,44,47,53,58,61,67,76,86,95,105,107,120,121]
    assert all(coral[i]['license']=='CC0-1.0' for i in sel)
    return [(hf,'rxr1/smithsonian-3d-glb',coral[i]['file_name'],f'coral/{i:03d}.glb') for i in sel]
def world():
    data=[json.loads(s) for s in (root/'fish/world.jsonl').read_text(encoding='utf8').splitlines()]
    return [(fish,o["id"]) for i,o in enumerate(data) if o['water']!='fresh' and i not in [12,16,30,43,68,69,74,97,98,99,106] and o['license']=='CC0-1.0']
def aquarium(path):
    assert re.fullmatch(r"[A-Za-z0-9_./-]+",path) and '..' not in path
    return get("https://cda-social.github.io/aquarium/"+path,'nachat/'+path)
def tasks(args):
    with futures.ThreadPoolExecutor(5) as ex:
        fs=[ex.submit(f,*a) for f,*a in args]
        for future in fs:future.result()
if __name__ == "__main__":
    if 'first' in sys.argv:
        tasks([(fish,'rhincodon_typus'),(fish,'pomacanthus_imperator'),(meta,),(corals,), (ph,'coral_ground_02'),(ph,'coast_sand_03'),(ph,'seaside_rock'), (ph,'sand_02')])
    if 'fish' in sys.argv:
        tasks([(fish,n) for n in sys.argv[2:]])
    if 'samples' in sys.argv:
        tasks([(get,'https://cda-social.github.io/aquarium/models-gallery.html','nachat/gallery.html')]+world()+specimens())
    if 'gallery' in sys.argv:
        tasks([(aquarium,p) for p in sys.argv[2:]])
    if 'coastal' in sys.argv:
        data=json.loads((root/'nachat/kit/manifest.json').read_text(encoding='utf8'))['items']
        ids=[*range(30),31,32,*range(36,45),*range(66,93),114,115,118,*range(122,140),141,142,143,172,174,175,176,177,178]
        paths=[('kit/fish/'+s) for s in ['README.md','LICENSE.txt']]
        for i in ids:
            item=list(data.values())[i]
            paths.extend(f['url'] for f in item['files'] if f.get('url','').endswith('.glb') and not f['url'].endswith('_lo.glb'))
        tasks([(aquarium,p) for p in paths])
    if 'rocks' in sys.argv:
        tasks([(boulder,s) for s in ['boulder_01','coast_rocks_05','coastal_cliff_01','coast_land_rocks_02']])
    if 'ship' in sys.argv:
        tasks([(ph,s) for s in ['metal_plate_02','weathered_planks']])
        import shutil
        terrain=root.parent/'game/assets/terrain'
        for asset,alias in [('metal_plate_02','iron'),('weathered_planks','teak')]:
            for k,lab in [('Diffuse','color'),('nor_gl','normal')]:
                target=terrain/(alias+'_'+lab+'.jpg')
                shutil.copyfile(root/'ph'/(asset+'_'+k+'.jpg'),target)
                opts=target.with_suffix('.jpg.import')
                if not opts.exists():
                    opts.write_text('[remap]\nimporter="texture"\ntype="CompressedTexture2D"\n[params]\ncompress/mode=2\ncompress/high_quality=true\nmipmaps/generate=true\n')

