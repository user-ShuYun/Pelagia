"""Render the two 60Hz programme tracks using local engine captures and game music."""
from pathlib import Path
import json,subprocess as sp,sys,shutil,os,hashlib,xml.etree.ElementTree as et
root=Path(__file__).resolve().parents[1]
edition=int(os.environ.get('PELAGIA_EDIT','3'))
work=root/'film' if edition==1 else root/'film'/f'cut{edition}'
work.mkdir(exist_ok=True)
audio=root/'game/assets/audio'
frames=root/'build'/f'take{edition:02d}'
master=work/'Pelagia-source.mp4'
stem=work/'Pelagia-theme.wav'
water=work/'Pelagia-sound.wav'
deliver=work/'Pelagia-verified.mp4'
script=Path.home()/'.codex/skills/video-production/scripts/eac-local.mjs'
def command(*args):
    sp.run([str(x) for x in args],check=True)
def sound():
    command('ffmpeg','-hide_banner','-loglevel','error','-y','-ss','52.5','-i',audio/'theme.pdat','-af','atrim=duration=75,volume=0.71,afade=t=in:d=0.83,afade=t=out:st=72.5:d=2.5','-ar','48000','-c:a','pcm_s24le',stem)
    args=['ffmpeg','-hide_banner','-loglevel','error','-y']
    cues=[
        ('water',0,0,75,0.31,0.41,1.3),
        ('abyss',2,44.0,17.1,0.37,1.48,1.58),
        ('spring',6,52.2,4.45,0.29,0.62,0.81),
        ('dive',0,0.03,4,0.34,0.01,0.8),
        ('breath0',0,4.63,3.5,0.145,0.01,0.21),
        ('sonar',0,11.62,3.86,0.35,0.01,0.33),
        ('click',0,14.6,1.98,0.41,0.001,0.5),
        ('found',0,14.99,2.35,0.235,0.015,0.41),
        ('swim',0,21.67,8.62,0.21,1.82,1.68),
        ('breath1',0,32.37,3.4,0.129,0.01,0.17),
        ('swim',2,37.92,7,0.19,1.2,0.93),
        ('breath2',0,48,3.4,0.139,0.01,0.23),
        ('abyss',6.64,66.73,6.81,0.27,0.68,1.44),
        ('swim',1,59.9,7.12,0.221,1.22,1.98),
        ('select',0,71.25,0.79,0.15,0.018,0.19)
    ]
    if edition>=2:
        cues+=[
            ('reef_snaps',.0,6.97,3.25,.121,.12,.34),
            ('steel',.0,29.74,5.1,.115,.42,1.36),
            ('motor',.0,33.43,4.71,.088,.32,.91),
            ('swish',.0,37.43,3.23,.164,.22,.71),
            ('biosonar',.0,59.97,3.11,.216,.058,.69),
            ('orca',.0,63.54,4.61,.119,.27,1.46),
            ('song_a',.0,67.143,7.72,.196,.218,2.01)
        ]
    fx=[]
    for i,(name,offset,start,length,amp,attack,release) in enumerate(cues):
        if name=="water":args+=['-stream_loop','-1']
        args+=['-i',audio/(name+'.pdat')]
        vol=str(amp)
        if name=='water':vol="'0.31-0.239*clip((t-43)/2,0,1)*clip((61-t)/2,0,1)':eval=frame"
        fx.append(f"[{i}:a]atrim=start={offset}:duration={length},asetpts=PTS-STARTPTS,volume={vol},afade=t=in:d={attack},afade=t=out:st={length-release}:d={release},adelay={round(start*1000)}:all=1[a{i}]")
    fx.append(''.join(f'[a{i}]' for i in range(len(cues)))+f'amix=inputs={len(cues)}:normalize=0:duration=longest,aresample=48000,asetpts=N/SR/TB,apad=whole_len=3600000,atrim=end_sample=3600000[mix]')
    command(*args,'-filter_complex',';'.join(fx),'-map','[mix]','-ar','48000','-c:a','pcm_s24le',water)
    for obj in [stem,water]:probe(obj)
def probe(obj,count=False):
    opt=['-count_frames'] if count else []
    data=json.loads(sp.check_output(['ffprobe','-v','error',*opt,'-show_entries','stream=codec_name,width,height,r_frame_rate,duration,nb_frames,nb_read_frames,sample_rate,channels','-of','json',str(obj)]))['streams']
    print(obj.name,data,flush=True)
    return data
def encode():
    shots=sorted(frames.glob('frame*.jpg'))
    assert len(shots)==4500 and all(s.name=='frame%06d.jpg'%i and s.stat().st_size>8000 for i,s in enumerate(shots))
    command('ffmpeg','-hide_banner','-loglevel','error','-y','-framerate',60,'-start_number',0,'-i',frames/'frame%06d.jpg','-frames:v',4500,'-vf','scale=1920:1080:in_range=full:out_range=tv:in_color_matrix=bt601:out_color_matrix=bt709,format=yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:v','libx264','-crf','13','-preset','veryfast','-threads','8','-movflags','+faststart','-an',master)
    assert probe(master)[0]['nb_frames']=='4500'
def op(action,**params):
    p=work/(action+'-in.json')
    p.write_text(json.dumps(params,ensure_ascii=False),encoding='utf-8')
    r=sp.run(['node',str(script),str(work),action,str(p)],capture_output=False,stdout=sp.PIPE)
    if r.returncode:
        print(r.stdout.decode('utf8','replace')[-800:])
        r.check_returncode()
    (work/(action+'-out.json')).write_bytes(r.stdout)
    return json.loads(r.stdout)
def project():
    p=op('project_create',title='深澜 · PELAGIA | 海洋实机演示',brief='20个引擎内录制镜头，海洋自然声与游戏配乐。',width=1920,height=1080,fps=60)
    key=p['id']
    (work/'latest.txt').write_text(key,'utf8')
    print('Created',key)
    clips=[]
    for i,obj in enumerate([master,stem,water]):
        p=op('asset_import',projectId=key,path=str(obj))
        a=next((a for a in p['assets'] if Path(a.get('path','')).name==obj.name),p['assets'][-1])
        print('Media',a.get('id'),a.get('duration'),a.get('name'))
        clips.append(dict(assetId=a['id'],start=0,duration=75,sourceIn=0,speed=1,volume=0 if i==0 else 1,track=i))
    p=op('timeline_update',projectId=key,revision=p['revision'],clips=clips,fadeIn=.56,fadeOut=1.19)
    print('Ready',p['revision'],len(p['clips']))
def render():
    key=(work/'latest.txt').read_text('utf8')
    result=op('job_submit',projectId=key,type="render",params=dict(quality="production"))
    print('JOB',result.get('status'),str(result.get('error',''))[:260])
    path=result.get('result') or result.get('output') or result
    print('MEDIA',str(path)[:430])
    if isinstance(path,dict) and 'path' in path:
        f=Path(path['path'])
        if f.is_file():
            streams=probe(f)
            assert len(streams)==2 and streams[0]['width']==1920 and int(streams[0]['nb_frames'])==4500
            shutil.copyfile(f,deliver)
    if result.get('status')=='failed':raise RuntimeError(result.get('error'))
def interchange():
    key=(work/'latest.txt').read_text('utf8')
    result=op('export',projectId=key,targets=['premiere-xml'])
    print('Export',str(result)[:460])
    for file in work.rglob('*.xml'):
        if file.stat().st_size<20:continue
        xml=et.parse(file).getroot()
        print('XML',file,xml.tag,len(xml.findall('.//clipitem')))
if __name__=='__main__':
    methods=dict(sound=sound,encode=encode,project=project,render=render,xml=interchange)
    for arg in sys.argv[1:]:methods[arg]()
