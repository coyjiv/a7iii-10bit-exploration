"""Extract a complete ELF from the v7 diagnostic output; fail on missing EOF."""
import re, sys, zipfile, struct
from pathlib import Path

def extract(text, out):
    matches=list(re.finditer(r'^== elf_full osal_uipc_ko\s*\n(.*?)^== end elf_full bytes (0x[0-9a-f]+)\s*$',text,re.M|re.S))
    if len(matches)!=1: raise ValueError('Expected one complete ELF with EOF marker')
    body,total=matches[0].groups(); total=int(total,16); data=bytearray()
    for line in body.splitlines():
        row=re.fullmatch(r'(0x[0-9a-f]+) ([0-9a-f]+)',line)
        if not row or int(row[1],16)!=len(data): raise ValueError('Invalid or noncontiguous row')
        chunk=bytes.fromhex(row[2])
        if not 1<=len(chunk)<=64: raise ValueError('Invalid row length')
        data.extend(chunk)
    if len(data)!=total or not 52<=total<=0x30000: raise ValueError('Invalid size')
    if data[:6]!=b'\x7fELF\x01\x01' or data[16:20]!=b'\x01\x00\x28\x00': raise ValueError('Invalid ARM ELF')
    phoff,shoff=struct.unpack_from('<II',data,28)
    phents,phnum,shents,shnum=struct.unpack_from('<HHHH',data,42)
    if phoff+phents*phnum>total or shoff+shents*shnum>total: raise ValueError('Truncated ELF tables')
    if phnum and phents!=32: raise ValueError('Invalid program header size')
    for i in range(phnum):
        _,off,_,_,size=struct.unpack_from('<IIIII',data,phoff+i*phents)
        if size and off+size>total: raise ValueError('Truncated segment')
    if shnum and shents!=40: raise ValueError('Invalid section header size')
    for i in range(shnum):
        _,typ,_,_,off,size=struct.unpack_from('<IIIIII',data,shoff+i*shents)
        if typ!=8 and size and off+size>total: raise ValueError('Truncated section')
    out.mkdir(parents=True,exist_ok=True); p=out/'osal_uipc.ko';p.write_bytes(data);print(p,total)
if __name__=='__main__':
    p=Path(sys.argv[1]);out=Path(sys.argv[2]) if len(sys.argv)>2 else p.parent/'elf_slices'
    if zipfile.is_zipfile(p):
        with zipfile.ZipFile(p) as z:
            names=[n for n in z.namelist() if n.endswith('/m3og_result.txt') or n=='m3og_result.txt']
            if len(names)!=1: raise ValueError('expected one m3og_result.txt')
            text=z.read(names[0]).decode('utf-8',errors='replace')
    else: text=p.read_text(errors='replace')
    extract(text,out)
