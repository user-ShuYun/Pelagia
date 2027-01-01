"""Build a Windows portable archive after both run-time acceptance passes."""
from credits import root,out,make,save
from pathlib import Path
import hashlib,zipfile,shutil,re,json,sys,os,time
def sha(path):
    with open(path,'rb') as f:
        h=hashlib.sha256()
        for buf in iter(lambda:f.read(1024*1024),b''): h.update(buf)
        return h.hexdigest()
def package():
    base=root/'checks'
    a,b=[(base/('retail_'+stem+'.log')).read_text('utf-8') for stem in ['acceptance','field']]
    for log in [a,b]:
        assert 'ERROR' not in log and 'SCRIPT ERROR' not in log
    passed=re.search(r'INTEGRATION (\d+) checks 0 failures',a)[1]
    filed,total,done,targets=re.search(r'FIELD verified (\d+)/(\d+) mission targets (\d+)/(\d+) sample',b).groups()
    assert filed==total and targets==done and 'missed=[]' in b
    assert a.count('QA arrival ')==18
    make()
    start=out/'开始潜水.txt'
    save(start.name,start.read_text('utf-8-sig'))
    binary=['Pelagia.exe','Pelagia.pck']
    cp=sha(out/binary[1])
    save('验证记录.txt',f"""深澜 · PELAGIA    |    Windows x64 独立版验收

使用随包的 Pelagia.exe 和 Pelagia.pck 进行自动化测试。
环境为 Windows x64、Godot 4.5.1 Forward+、NVIDIA GeForce RTX 5060 Laptop GPU。
测试使用独立目录，音频输出使用空设备。检查了声音资源的解码与时长。
未在其他型号的电脑和显卡上确认性能。发行程序未做商业代码签名。

交互与资源
共 {passed} 次自动断言，失败 0 次。覆盖标题进入、操作与设置、声呐、考察选择、
三个首项任务拍摄目标、相册解码、搜索、跟随镜头、航点、保存及恢复、
所有图鉴模型与材质、地图接缝、观测站入口和碰撞等。
检查了海面反射、附近鱼群的避让，以及 17 处海葵内小丑鱼的活动和退避。
手柄使用模拟输入检查，覆盖摇杆与扳机、菜单、拍摄和断开暂停。未连接实体手柄。

场景和取景
18 个潜点全部落在有效水域。镜头识别 {filed} / {total} 个条目，覆盖 {done} / {targets} 个考察目标。
测试脚本在不同站位重新定位目标，更新水下生物的移动和避让，再用游戏内的
取景逻辑检查视线与识别结果。首项考察实际写入照片，其余为取景可达性检查。
实测未覆盖所有潜水路线、每种视角和长时间游玩。局部模型间仍有可能相互穿插。

文件完整性    ·    SHA-256
{sha(out/binary[0])}    Pelagia.exe
{cp}    Pelagia.pck""")
    entries=binary+['开始潜水.txt','来源与许可.txt','验证记录.txt','Fish-Kit-license.txt','World-Fish-license.txt','Godot-license.txt','Godot-third-party.txt']
    sha_by_name={name:sha(out/name) for name in entries}
    path=root/'Pelagia-Windows-x64.zip'
    tmp=root/'build'/'windows-tmp.zip'
    with zipfile.ZipFile(tmp,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=3,allowZip64=True) as z:
        for name in entries:
            print('packing',name)
            z.write(out/name,'Pelagia/'+name)
    with zipfile.ZipFile(tmp) as z:
        assert z.testzip() is None
        assert len(z.namelist())==len(entries)
        for k in z.namelist():
            h=hashlib.sha256()
            with z.open(k) as f:
                for buf in iter(lambda:f.read(1024*1024),b''):h.update(buf)
            assert h.hexdigest()==sha_by_name[k.split('/')[-1]],k
    os.replace(tmp,path)
    checksum=sha(path)
    path.with_suffix('.zip.sha256').write_text(checksum+'  '+path.name+'\n',encoding='ascii')
    print('ZIP verified CRC32 and SHA-256',path.stat().st_size,checksum)
if __name__=='__main__':package()
