"""Extract complete, contiguous ELF slices from a v5 dump ZIP or result text."""
import re, sys, zipfile
from pathlib import Path
EXPECTED = {'libObj_header':(0,0x1000),'libMWF_header':(0,0x1000),'libObj_callback':(0x7f0000,0x8000),'libMWF_callback':(0x1a000,0x8000)}
def extract(text, out):
    out.mkdir(exist_ok=True,parents=True)
    found=set()
    for m in re.finditer(r'^== elf_slice (\w+) offset (0x[0-9a-f]+) len (0x[0-9a-f]+)\s*\n(.*?)^== end elf_slice\s*$',text,re.M|re.S):
        name,off,length,body=m.groups(); off=int(off,16);length=int(length,16)
        if EXPECTED.get(name)!=(off,length) or name in found: raise ValueError('unexpected slice '+name)
        data=bytearray()
        for line in body.splitlines():
            row=re.fullmatch(r'(0x[0-9a-f]+) ([0-9a-f]+)',line)
            if not row or int(row[1],16)!=off+len(data): raise ValueError('invalid/short slice '+name)
            chunk=bytes.fromhex(row[2]);
            if len(chunk)!=min(64,length-len(data)): raise ValueError('invalid row size '+name)
            data.extend(chunk)
        if len(data)!=length: raise ValueError('incomplete '+name)
        (out/f'{name}_{off:08x}.bin').write_bytes(data);found.add(name)
    if found!=set(EXPECTED): raise ValueError('missing slices: '+str(set(EXPECTED)-found))
    print('All four slices extracted:',out)
if __name__=='__main__':
    p=Path(sys.argv[1]);out=Path(sys.argv[2]) if len(sys.argv)>2 else p.parent/'elf_slices'
    if zipfile.is_zipfile(p):
        with zipfile.ZipFile(p) as z:
            names=[n for n in z.namelist() if n.endswith('/m3og_result.txt') or n=='m3og_result.txt']
            if len(names)!=1: raise ValueError('expected one m3og_result.txt')
            text=z.read(names[0]).decode('utf-8',errors='replace')
    else: text=p.read_text(errors='replace')
    extract(text,out)
