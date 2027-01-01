"""Copy final unmodified screen grabs for the stand-alone Windows build."""
from pathlib import Path
import re,hashlib,struct,shutil
root=Path(__file__).resolve().parents[1]
checks=root/'checks'
gallery=root/'实机画廊'
gallery.mkdir(exist_ok=True)
sites=re.findall(r'^\s*\["([A-Z])","([^"]+)","[^"]+",Vector3\(', (root/'game/scripts/survey.gd').read_text(encoding='utf-8'),re.M)
assert len(sites)==18
sites += [('canopy','林冠见光'),('door','观测站入口'),('surface','仰望海面'),('night','月夜浅礁')]
extras=[('title','主界面'),('play','游动与识别'),('guide','三维图鉴'),('zoom','长焦取景'),('map','潜点海图'),('strange','考察任务')]
def file_info(name):
    with name.open('rb') as f:
        data=f.read(24)
        assert data[:8]==bytes.fromhex('89504e470d0a1a0a')
        return struct.unpack('>II',data[16:])
def digest(f):return hashlib.sha256(f.read_bytes()).hexdigest()
for i,(code,label) in enumerate(sites+extras,1):
    src=checks/((('prism13_' if i<=len(sites) else 'final13_'))+code+'.png')
    res=file_info(src)
    assert res==((2560,1440) if i<=len(sites) else (1920,1080)),(src,res)
    dst=gallery/(f'{i:02d}-'+label+'.png')
    shutil.copyfile(src,dst)
    assert digest(src)==digest(dst)
special=[('host0','粉色海葵'),('host11','蓝紫海葵'),('reflection','水面倒影')]
for i,(code,label) in enumerate(special,len(sites)+len(extras)+1):
    src=checks/('prism13_'+code+'.png')
    assert file_info(src)==(2560,1440)
    target=gallery/(f'{i:02d}-'+label+'.png')
    shutil.copyfile(src,target)
    assert digest(target)==digest(src)
print(len(sites)+len(special),'full resolution world views',len(extras),'HUD views')

