"""Extract bounded v12 image windows and validate offsets/lengths."""
import re, sys, zipfile, json, hashlib
from pathlib import Path
RANGES={(0,0x4000),(0x10000,0x14000)}
def extract(text,out):
    out.mkdir(parents=True,exist_ok=True)
    seen=set(); report=[]
    for section in re.split(r'^== boot source ',text,flags=re.M)[1:]:
        path=section.splitlines()[0].strip()
        if path!='/system/vmlinux.bin': continue
        m=re.search(r'^range (0x[0-9a-f]+) (0x[0-9a-f]+)$',section,re.M)
        if not m: raise ValueError('Missing range')
        start,cap=map(lambda x:int(x,16),m.groups())
        if (start,cap) not in RANGES or (start,cap) in seen: raise ValueError('Unexpected/duplicate range')
        seen.add((start,cap))
        size=re.search(r'^mode (0x[0-9a-f]+) size (0x[0-9a-f]+) (0x[0-9a-f]+)$',section,re.M)
        if not size or int(size[2],16)!=0 or start+cap>int(size[3],16): raise ValueError('Invalid source size')
        m=re.search(r'^== boot hex\s*\n(.*?)^== end boot hex bytes (0x[0-9a-f]+) (eof|partial)(?: error 0x[0-9a-f]+)?\s*$',section,re.M|re.S)
        if not m: raise ValueError('Missing sample terminator')
        body,total,status=m.groups(); data=bytearray()
        for line in body.splitlines():
            row=re.fullmatch(r'(0x[0-9a-f]+) ([0-9a-f]+)',line)
            if not row or int(row[1],16)!=len(data): raise ValueError('Invalid row offset')
            chunk=bytes.fromhex(row[2]);
            if not 1<=len(chunk)<=64: raise ValueError('Invalid row length')
            data.extend(chunk)
        if len(data)!=int(total,16) or len(data)!=cap: raise ValueError('Incomplete sample')
        f=out/f'vmlinux_{start:08x}_{cap:08x}.bin';f.write_bytes(data)
        report.append(dict(file=f.name,offset=start,size=len(data),sha256=hashlib.sha256(data).hexdigest(),candidate_va=0x60108000+start))
    if seen!=RANGES: raise ValueError('Missing expected windows')
    (out/'windows.json').write_text(json.dumps(report,indent=2))
    print(json.dumps(report,indent=2))
if __name__=='__main__':
    p=Path(sys.argv[1]);out=Path(sys.argv[2]) if len(sys.argv)>2 else p.parent/'kernel_samples_v12'
    if zipfile.is_zipfile(p):
        with zipfile.ZipFile(p) as z:
            names=[n for n in z.namelist() if n.endswith('/m3og_result.txt') or n=='m3og_result.txt']
            if len(names)!=1: raise ValueError('Expected one m3og_result.txt')
            text=z.read(names[0]).decode(errors='replace')
    else: text=p.read_text(errors='replace')
    extract(text,out)
