"""Extract complete V27 memory windows from a dump ZIP or m3og_result.txt."""
import argparse, hashlib, json, re, zipfile
from pathlib import Path
HEADER=re.compile(r'^== mem (v28_\w+) va (0x[0-9a-f]+) phys (0x[0-9a-f]+) len (0x[0-9a-f]+)$')
ROW=re.compile(r'^(0x[0-9a-f]+) ([0-9a-f]+)$')
def extract(text,out):
    lines=text.splitlines(); report={'windows':[],'rejected':[],'refs':[l for l in lines if l.startswith('V27 REF ')],'summary':[l for l in lines if l.startswith(('V27 SUMMARY','V27 REFUSED'))]}; i=0
    while i<len(lines):
        m=HEADER.fullmatch(lines[i]); i+=1
        if not m:continue
        name,va,pa,n=m.groups(); va,pa,n=map(lambda x:int(x,16),(va,pa,n)); data=bytearray(); valid=0<n<=0x4000 and va-pa==0x60000000
        while i<len(lines) and (r:=ROW.fullmatch(lines[i])):
            if int(r[1],16)!=va+len(data) or len(r[2])%2 or len(r[2])>64:valid=False
            if len(r[2])%2==0:data.extend(bytes.fromhex(r[2]))
            i+=1
        end=i<len(lines) and lines[i]=='== end'
        if end:i+=1
        if not valid or not end or len(data)!=n:report['rejected'].append({'name':name,'va':hex(va),'bytes':len(data)});continue
        f=f'{name}_{va:08x}.bin';(out/f).write_bytes(data);report['windows'].append({'file':f,'va':hex(va),'size':n,'sha256':hashlib.sha256(data).hexdigest()})
    return report
def main():
    p=argparse.ArgumentParser();p.add_argument('dump',type=Path);p.add_argument('--out',type=Path,default=Path('v28_extracted'));a=p.parse_args()
    if zipfile.is_zipfile(a.dump):
        with zipfile.ZipFile(a.dump) as z:
            names=[n for n in z.namelist() if n.rsplit('/',1)[-1]=='m3og_result.txt']
            if len(names)!=1:raise ValueError('expected one m3og_result.txt')
            text=z.read(names[0]).decode(errors='replace')
    else:text=a.dump.read_text(errors='replace')
    a.out.mkdir(parents=True,exist_ok=True);r=extract(text,a.out);(a.out/'summary.json').write_text(json.dumps(r,indent=2));print(f"{len(r['windows'])} complete windows; {len(r['rejected'])} rejected; {len(r['refs'])} candidates")
if __name__=='__main__':main()
