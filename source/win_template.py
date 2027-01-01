"""Retrieve just the Windows release member of the official Godot archive."""
import io, struct, subprocess, zipfile
from pathlib import Path
build=Path(__file__).resolve().parent.parent/'build'
url="https://godot-releases.nbg1.your-objectstorage.com/4.5.1-stable/Godot_v4.5.1-stable_export_templates.tpz"
def fetch(start,end):
    if end<start:return b''
    data=subprocess.check_output(['curl.exe','-sSLf','--proto','=https','--connect-timeout','15','--max-time','155','--retry','3','--max-filesize',str(end-start+1),'-r',str(start)+'-'+str(end),url])
    assert len(data)==end+1-start,(start,end,len(data))
    return data
class Remote(io.RawIOBase):
    N=1355592535
    def __init__(self):self.p=0;self.low=self.N-150000;self.buf=fetch(self.low,self.N-1);self.block=0;self.h=b''
    def seekable(self):return True
    def tell(self):return self.p
    def seek(self,offset,whence=0):
        self.p=[0,self.p,self.N][whence]+offset
        return self.p
    def read(self,n=-1):
        old=self.p;end=self.N-1 if n<0 else min(self.p+n-1,self.N-1);self.p=end+1
        if old>=self.low:return self.buf[old-self.low:self.p-self.low]
        if self.block and self.block<=old<self.block+len(self.h):return self.h[old-self.block:self.p-self.block]
        return fetch(old,end)
r=Remote()
with zipfile.ZipFile(r) as zip:
    name='templates/windows_release_x86_64.exe'
    f=zip.getinfo(name)
    print('x64 template',f.file_size,f.compress_size,f.header_offset)
    r.block=f.header_offset
    r.h=fetch(r.block,r.block+f.compress_size+1023)
    binary=zip.read(name)
    assert binary[:2]==b'MZ'
    (build/'godot-win64.exe').write_bytes(binary)
    print('Archive CRC checked',len(binary))

