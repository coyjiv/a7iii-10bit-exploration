"""Decode VBB probe trace offline. Never dereferences candidate pointers."""
import argparse,csv,struct,zipfile,re
from pathlib import Path
from collections import Counter
H=struct.Struct('<12I'); R=struct.Struct('<8I304s60s60s6s2s1764s256s256sI57520s'); F=struct.Struct('<4I')
EXPECTED=(0x32415256,2,60264,5,0,0x64134e84,0x64193c60,0x641dd308,0x63e3458d,0x6435643c,0x64356064,8000)
def read_trace(p):
    if p.suffix.lower()=='.zip':
        with zipfile.ZipFile(p) as z:
            blobs=[z.read(n) for n in z.namelist() if n.rsplit('/',1)[-1]=='m3og_result.txt' and z.getinfo(n).file_size<=900*1024]
        blobs=[b for b in blobs if b'== live_binary\n' in b.replace(b'\r\n',b'\n')]
        if len(blobs)!=1: raise ValueError('Need exactly one collect result')
        raw=blobs[0]
    else: raw=p.read_bytes()
    if raw.startswith(b'VRA2'):return raw
    m=re.search(rb'^== live_binary\r?\n(.*?)^== end\r?$',raw,re.M|re.S)
    if not m:raise ValueError('No live_binary section')
    return bytes.fromhex(m.group(1).decode('ascii'))
def decode(raw,out):
    if len(raw)<H.size or H.unpack_from(raw)!=EXPECTED:raise ValueError('Bad array header')
    rest=raw[H.size:]; footer=None
    if len(rest)>=F.size and (len(rest)-F.size)%R.size==0:
        f=F.unpack_from(rest,len(rest)-F.size)
        if f[0]==0x32455256 and f[1]==(len(rest)-F.size)//R.size and f[2]<=7 and f[3]==0:footer=f;rest=rest[:-F.size]
    if len(rest)%R.size or len(rest)//R.size>5:raise ValueError('Bad trace length')
    out.mkdir(parents=True,exist_ok=True)
    rows=[];prev=-1;t0=None
    for i,r in enumerate(R.iter_unpack(rest)):
        seq,sec,ns,status,sync,out_sync,sync2,out2,c,a,b,profile,pad,prefix,around_a,around_b,frame_after,records=r
        t=sec+ns/1e9
        if seq!=i or ns>=1000000000 or status>8191 or pad!=b'\0\0' or t<prev:raise ValueError('Bad record')
        prev=t
        if t0 is None:t0=t
        ctx=prefix+c
        end,ptr,n=[struct.unpack_from('<I',ctx,o)[0] for o in (0x770,0x778,0x77c)]
        frame=struct.unpack_from('<H',ctx,0x806)[0]
        valid=status==8191 and (end,ptr,n)==(0x71780f88,0x71772ed8,20)
        rows.append(dict(seq=i,t_s=round(t-t0,6),status=status,valid=valid,frame_before=frame,frame_after=frame_after,array_va=hex(ptr),array_end=hex(end),count=n,nonzero_bytes=sum(x!=0 for x in records) if valid else '',profile=profile.hex()))
        if valid:
            (out/f'array_{i:02}.bin').write_bytes(records)
            (out/f'context_{i:02}.bin').write_bytes(ctx)
    with (out/'samples.csv').open('w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]) if rows else ['empty']);w.writeheader();w.writerows(rows)
    print('Samples',len(rows),'valid',sum(r['valid'] for r in rows),'footer',footer)
    print('Array reads are not atomic; neither pointer fields nor pixel format are proved.')
    return rows,footer
if __name__=='__main__':
    p=argparse.ArgumentParser(description='Decode VBB array live trace');p.add_argument('capture',type=Path);p.add_argument('--out',type=Path,default=Path('array_analysis'));a=p.parse_args();decode(read_trace(a.capture),a.out)
