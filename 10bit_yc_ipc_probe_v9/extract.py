"""Extract v9 kernel module samples; distinguish complete files from prefixes."""
import re, sys, zipfile, struct
from pathlib import Path

def extract(text,out):
    out.mkdir(parents=True,exist_ok=True)
    allowed={'/usr/kmod/osal_uipc.ko':192*1024,'/usr/kmod/codec_drv.ko':48*1024,'/usr/kmod/dmm.ko':16*1024}
    seen=set()
    for section in re.split(r'^== boot source ',text,flags=re.M)[1:]:
        path=section.splitlines()[0].strip()
        if path not in allowed or path in seen: raise ValueError('Unexpected or duplicate source')
        seen.add(path)
        m=re.search(r'^== boot hex\s*\n(.*?)^== end boot hex bytes (0x[0-9a-f]+) (eof|partial)(?: error 0x[0-9a-f]+)?\s*$',section,re.M|re.S)
        if not m:
            print(path, 'no complete sample block'); continue
        body,total,status=m.groups(); data=bytearray()
        for line in body.splitlines():
            row=re.fullmatch(r'(0x[0-9a-f]+) ([0-9a-f]+)',line)
            if not row or int(row[1],16)!=len(data): raise ValueError('Invalid row or offset')
            chunk=bytes.fromhex(row[2])
            if not 1<=len(chunk)<=64: raise ValueError('Invalid row size')
            data.extend(chunk)
        if len(data)!=int(total,16) or len(data)>allowed[path]: raise ValueError('Invalid sample length')
        if len(data)<52 or data[:6]!=b'\x7fELF\x01\x01' or struct.unpack_from('<HH',data,16)!=(1,40):
            raise ValueError('Expected ARM little-endian ET_REL: '+path)
        if status=='eof':
            size=re.search(r'^mode 0x[0-9a-f]+ size (0x[0-9a-f]+) (0x[0-9a-f]+)$',section,re.M)
            if not size or (int(size[1],16)<<32 | int(size[2],16))!=len(data): raise ValueError('File size mismatch')
            shoff=struct.unpack_from('<I',data,32)[0]; entsize,count=struct.unpack_from('<HH',data,46)
            if not count or entsize!=40 or shoff+entsize*count>len(data): raise ValueError('Invalid section table')
            for i in range(count):
                typ,off,n=struct.unpack_from('<I8xII',data,shoff+i*entsize+4)
                if typ!=8 and off+n>len(data): raise ValueError('Section outside file')
        f=out/(Path(path).name+('.prefix' if status=='partial' else ''));f.write_bytes(data);print(path,status,len(data),f)
    if not seen: raise ValueError('No v9 source blocks')
if __name__=='__main__':
    p=Path(sys.argv[1]);out=Path(sys.argv[2]) if len(sys.argv)>2 else p.parent/'module_samples'
    if zipfile.is_zipfile(p):
        with zipfile.ZipFile(p) as z:
            names=[n for n in z.namelist() if n.endswith('/m3og_result.txt') or n=='m3og_result.txt']
            if len(names)!=1: raise ValueError('Expected one m3og_result.txt')
            text=z.read(names[0]).decode(errors='replace')
    else: text=p.read_text(errors='replace')
    extract(text,out)
