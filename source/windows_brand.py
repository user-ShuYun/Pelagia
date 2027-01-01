"""Assign the game's own multi-resolution application icon to a fresh copy
of the stock, unsigned Windows template. No changes to editor or template."""
from pathlib import Path
from ctypes import WinDLL,WINFUNCTYPE,c_int,c_bool,c_void_p,c_size_t,c_wchar_p,c_ushort,c_uint,byref,string_at,wstring_at,get_last_error,WinError
import struct,shutil
root=Path(__file__).resolve().parents[1]
build=root/'build'
out=root/'Windows'/'Pelagia.exe'
src=build/'godot-win64.exe'
work=build/'Pelagia-icon.exe'
icon=(build/'pelagia.ico').read_bytes()
assert icon[:4]==b'\0\0\1\0'
kernel=WinDLL("kernel32",use_last_error=True)
ptr=c_void_p
def dllcall(name,result,*args):
    f=getattr(kernel,name)
    f.restype=result
    f.argtypes=args
    return f
def require(value):
    if not value:raise WinError(get_last_error())
    return value
load=dllcall("LoadLibraryExW",ptr,c_wchar_p,ptr,c_uint)
free=dllcall("FreeLibrary",c_int,ptr)
begin=dllcall("BeginUpdateResourceW",ptr,c_wchar_p,c_int)
write=dllcall("UpdateResourceW",c_int,ptr,ptr,ptr,c_ushort,ptr,c_uint)
end=dllcall("EndUpdateResourceW",c_int,ptr,c_int)
NameCB=WINFUNCTYPE(c_int,ptr,ptr,ptr,c_size_t)
LangCB=WINFUNCTYPE(c_int,ptr,ptr,ptr,c_ushort,c_size_t)
enum_names=dllcall("EnumResourceNamesW",c_int,ptr,ptr,NameCB,c_size_t)
enum_languages=dllcall("EnumResourceLanguagesW",c_int,ptr,ptr,ptr,LangCB,c_size_t)
def resources(file):
    h=require(load(str(file),None,2))
    found=[]
    @LangCB
    def lang(h,t,n,language,user):
        found.append((t,n if n<65536 else wstring_at(n),language))
        return 1
    @NameCB
    def name(h,t,n,user):
        if n:enum_languages(h,t,n,lang,0)
        return 1
    for group in (3,14):enum_names(h,group,name,0)
    free(h)
    return found
def brand():
    shutil.copyfile(src,work)
    stock=resources(work)
    print('Template icon identifiers',stock)
    groups=[item for item in stock if item[0]==14] or [(14,1,1033)]
    h=require(begin(str(work),0))
    try:
        data=icon[:6]
        n=struct.unpack_from('<H',icon,4)[0]
        for i in range(n):
            pos=6+i*16
            size,offset=struct.unpack_from('<II',icon,pos+8)
            raw=icon[offset:offset+size]
            data+=icon[pos:pos+12]+struct.pack('<H',i+1)
            for language in set(l for t,g,l in groups):require(write(h,3,i+1,language,raw,len(raw)))
        for t,k,l in groups:require(write(h,t,k if type(k)==int else c_wchar_p(k),l,data,len(data)))
    except:
        end(h,1)
        raise
    require(end(h,0))
    built=resources(work)
    assert len([r for r in built if r[0]==3])>=n
    print('Icon levels',n,'file bytes',work.stat().st_size)
    shutil.copyfile(work,out)
if __name__=='__main__':brand()
