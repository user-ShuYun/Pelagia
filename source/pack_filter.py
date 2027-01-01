"""Exclude unused fish studies from the retail build, including alternate
shark meshes and superseded textures. All source stages stay in the project."""
from meshlib import *
import re
rows=json.loads((ASSETS/'species.json').read_text('utf8'))
models={q['model'] for q in rows}
skins={q['model'] for q in rows if q['skin'] in (0,50)}
unused=list((ASSETS/'terrain').glob('*_ao.jpg'))+list((ASSETS/'terrain').glob('*_height.jpg'))
for folder,glob,prefix,active in [('fauna','*.webp','',skins),('meshes','f_*.res','f_',models)]:
    for path in sorted((ASSETS/folder).glob(glob)):
        if path.stem[len(prefix):] not in active:unused.append(path)
for name in models:assert (ASSETS/'meshes'/('f_'+name+'.res')).exists(),name
for name in skins:assert (ASSETS/'fauna'/(name+'.webp')).exists(),name
dest=GAME/'export_presets.cfg'
exclude=','.join(p.relative_to(GAME).as_posix() for p in unused)
text=re.sub('exclude_filter=.*?\n','exclude_filter="'+exclude+'"\n',dest.read_text('utf8'))
dest.write_text(text,encoding='utf8')
print('Ship',len(models),'models and',len(skins),'albedo maps. Excluded',len(unused),'unused assets,',round(sum(p.stat().st_size for p in unused)/1024/1024,2),'MiB')
