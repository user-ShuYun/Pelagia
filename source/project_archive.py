"""Make a self-contained, editable Godot project with no editor cache."""
from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
import hashlib,sys,os,re,json
root=Path(__file__).resolve().parents[1]
game=root/'game'
dist=root/'Pelagia-Godot-4.5.zip'
tmp=root/'build'/'project-archive.zip'
def sha(file):
    h=hashlib.sha256()
    with file.open('rb') as f:
        for part in iter(lambda:f.read(1048576),b''):h.update(part)
    return h.hexdigest()
def create():
    preset=(game/'export_presets.cfg').read_text('utf8')
    excluded=set(re.findall(r'exclude_filter="([^"]*)"',preset)[0].split(','))
    excluded|={key+'.import' for key in excluded}
    types={'.gd','.uid','.cfg','.gdshader','.gdshaderinc','.res','.json','.pdat','.png','.svg','.jpg','.webp','.import','.tscn','.godot'}
    files=[]
    for f in sorted(game.rglob('*')):
        path=f.relative_to(game)
        if '.godot' in path.parts or f.is_symlink() or not f.is_file():continue
        if path.as_posix() in excluded:continue
        if f.suffix not in types:raise ValueError(path)
        files.append(f)
    files += [root/'notes.md']
    files += [root/'Windows'/name for name in ['开始潜水.txt','来源与许可.txt','Fish-Kit-license.txt','Godot-license.txt','World-Fish-license.txt','Godot-third-party.txt']]
    prefix='Pelagia/'
    stamps={}
    with ZipFile(tmp,'w',ZIP_DEFLATED,compresslevel=2) as z:
        z.writestr(prefix+'checks/.gdignore','')
        for f in files:
            name=prefix+f.relative_to(root).as_posix()
            stamps[name]=sha(f)
            z.write(f,name)
        z.writestr(prefix+'SHA256SUMS.txt',''.join(f'{v}  {n[len(prefix):]}\n' for n,v in stamps.items()))
    print('Prepared',len(stamps),'files,',tmp.stat().st_size,'bytes')
    with ZipFile(tmp) as z:
        assert z.testzip() is None
        for name in stamps:
            assert hashlib.sha256(z.read(name)).hexdigest()==stamps[name],name
        assert not any('/.godot/' in a for a in z.namelist())
        assert prefix+'game/project.godot' in stamps
    os.replace(tmp,dist)
    total=sha(dist)
    dist.with_suffix('.zip.sha256').write_text(total+'  '+dist.name+'\n',encoding='ascii')
    print('ZIP source verified',total)
def unpack(folder):
    dest=root/'build'/folder
    dest.mkdir(exist_ok=False)
    with ZipFile(dist) as z:z.extractall(dest)
    print('Freshly extracted into',dest)
if __name__=='__main__':
    create()
    if len(sys.argv)>1:unpack(sys.argv[1])
