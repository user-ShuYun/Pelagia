"""Assemble a readable inventory from the same manifest used by the game."""
from pathlib import Path
import json,shutil
from fetch import specimens
src=Path(__file__).resolve().parent
root=src.parent
out=root/'Windows'
def read(p):return json.loads(p.read_text('utf-8'))
def entries(p,key):
    records=map(json.loads,(src/p).read_text('utf-8').splitlines())
    return {r[key]:r for r in records}
def save(p,txt):
    (out/p).write_bytes(('\ufeff'+txt.strip()+'\n').replace('\r','').replace('\n','\r\n').encode('utf-8'))
def make():
    world=entries('fish/world.jsonl','id')
    museum=entries('si.jsonl','file_name')
    library=read(root/'game/assets/species.json')
    fish=read(src/'prepared_fish.json')
    kit={p.stem:p.relative_to(src/'nachat').as_posix() for p in (src/'nachat/fish').rglob('*.glb')}
    groups={'nachat':[],'world':[],'studio':[]}
    for i,o in enumerate(library,1):
        key=o['model']
        ident=f"{i:03d}    {o['name']}    {o['en']}"
        pack=fish[key]['source'] if o['skin']==0 else 'studio'
        if pack=='world':
            node=world[key]
            assert node['license']=='CC0-1.0'
            ident+='    '+node['file_name']
        if pack=='nachat':ident+='    '+kit[key]
        groups[pack].append(ident)
    samples=[]
    for x in specimens():
        node=museum[x[2]]
        assert node['license']=='CC0-1.0' and (src/x[3]).is_file()
        samples.append(node['title']+'\n    '+node['authors']+'\n    '+node['file_name'])
    def join(arr):return '\n'.join(arr)
    text=f"""深澜 · PELAGIA    |    来源与许可

本作以虚构海域为背景。程序生成的海床、洋流、场景布局、考察目标和游戏音频
与下列开放素材共同组成游戏。模型按水下呈现需要进行减面、重建、重新设色、
动画绑定或材质处理。机构和作者名称仅用于标明出处。

引擎和运行环境
Godot Engine 4.5.1  ·  https://godotengine.org/license/
引擎的 MIT 许可及随附组件授权见 Godot-license.txt 和 Godot-third-party.txt。
界面调用系统已安装的字体。发行文件未附带 Windows 系统字体。

公共领域素材
CC0 1.0 Universal  ·  https://creativecommons.org/publicdomain/zero/1.0/
完整声明见 https://creativecommons.org/publicdomain/zero/1.0/legalcode

地表、岩石和沉船材料
Poly Haven  ·  https://polyhaven.com/license
{join(['https://polyhaven.com/a/'+p.stem for p in sorted((src/'ph').glob('*.json'))])}

珊瑚扫描标本    ·    {len(samples)} 件
Smithsonian Institution Open Access  ·  https://3d.si.edu/corals/
开放模型集合 https://huggingface.co/datasets/rxr1/smithsonian-3d-glb
以下为原始数据集名称和文件路径，保留原始标签。

{join(samples)}

鱼类模型    ·    {len(groups['nachat'])} 项
Fish Kit  ·  @nachat_dayo  ·  https://cda-social.github.io/aquarium/models-gallery.html
随附原始许可 Fish-Kit-license.txt。列出游戏编号、显示名称和原始模型文件。

{join(groups['nachat'])}

鱼类模型    ·    {len(groups['world'])} 项
World Fish GLB  ·  CodePawl / rxr1  ·  fish-kit method by @nachat_dayo
https://huggingface.co/datasets/rxr1/world-fish-glb
随附原始许可 World-Fish-license.txt。

{join(groups['world'])}

游戏项目制作的生物模型    ·    {len(groups['studio'])} 项
根据各类生物轮廓、泳姿和花纹编写参数化几何、表面绘制与动画程序。
这些项目不属于上方列出的开放模型包。

{join(groups['studio'])}

生物形态、环境设计与图鉴撰写参考
下列网站用作观察与核对资料，未将其照片作为游戏贴图。
https://fishdb.sinica.edu.tw/taxon/381266-fishdb/occurrence
https://fishesofaustralia.net.au/home/species/1029
https://fishesofaustralia.net.au/home/species/655
https://fishesofaustralia.net.au/home/species/318
https://fishesofaustralia.net.au/Home/species/5025
https://www.fisheries.noaa.gov/species/giant-manta-ray
https://www.floridamuseum.ufl.edu/discover-fish/species-profiles/great-hammerhead/
https://www.mbari.org/project/osedax-studies/
https://www.montereybayaquarium.org/animals-the-ocean/animals-a-to-z/jellies
https://ocean.si.edu/ocean-life/invertebrates/giant-squid
https://www.mbari.org/animal/bigfin-squid/
https://www.montereybayaquarium.org/animals-the-ocean/animals-a-to-z/wunderpus
https://australian.museum/learn/animals/fishes/giant-cuttlefish/
https://fishesofaustralia.net.au/Home/family/12
https://fishesofaustralia.net.au/home/family/135
https://fishesofaustralia.net.au/Home/family/319
https://fishesofaustralia.net.au/home/family/308
https://fishesofaustralia.net.au/Home/family/54
https://fishesofaustralia.net.au/Home/family/260
https://fishesofaustralia.net.au/Home/family/50
https://fishesofaustralia.net.au/Home/family/259
https://fishesofaustralia.net.au/Home/species/762
https://fishesofaustralia.net.au/Home/species/2209
https://fishesofaustralia.net.au/home/species/2475
https://fishesofaustralia.net.au/home/species/457
https://fishesofaustralia.net.au/home/genus/1272
"""
    save("来源与许可.txt",text)
    shutil.copyfile(src/'nachat/kit/fish/LICENSE.txt',out/'Fish-Kit-license.txt')
    shutil.copyfile(src/'fish/LICENSES.md',out/'World-Fish-license.txt')
    print('Verified credits',len(samples),{k:len(g) for k,g in groups.items()})
if __name__=="__main__":make()
