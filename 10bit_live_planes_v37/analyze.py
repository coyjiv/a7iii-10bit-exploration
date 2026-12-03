"""Offline decoder for live_v31 collect result. No USB or camera access."""
import argparse,csv,io,struct,zipfile,re
from pathlib import Path
from collections import Counter
H=struct.Struct('<12I');R=struct.Struct('<8I304s60s60s6s2s300s8s32s6s2s');F=struct.Struct('<4I')
EXPECTED=(0x31564333,31,812,240,500000000,0x64134e84,0x64193c60,0x641dd308,0x63e3458d,0x6435643c,0x64356064,0)
def read_trace(p):
    if p.suffix.lower()=='.zip':
        with zipfile.ZipFile(p) as z:
            names=[n for n in z.namelist() if n.endswith('/m3og_result.txt') or n=='m3og_result.txt']
            blobs=[z.read(n) for n in names if z.getinfo(n).file_size<=900*1024]
        blobs=[b for b in blobs if b'== live_binary\n' in b.replace(b'\r\n',b'\n')]
        if len(blobs)!=1: raise ValueError('ZIP must contain exactly one collect result')
        raw=blobs[0]
    else: raw=p.read_bytes()
    if raw.startswith(b'3CV1'):return raw
    m=re.search(rb'^== live_binary\r?\n(.*?)^== end\r?$',raw,re.M|re.S)
    if not m: raise ValueError('No live_binary section: use collect result, not arm result')
    return bytes.fromhex(m.group(1).decode('ascii'))
def decode(raw):
    if len(raw)<H.size or H.unpack_from(raw)!=EXPECTED:raise ValueError('Invalid header')
    rest=raw[H.size:];footer=None
    if len(rest)>=F.size and (len(rest)-F.size)%R.size==0:
        f=F.unpack_from(rest,len(rest)-F.size)
        if f[0]==0x31444e45 and f[1]==(len(rest)-F.size)//R.size and f[2]<=7 and f[3]==0:footer=f;rest=rest[:-F.size]
    if len(rest)%R.size or len(rest)//R.size>240:raise ValueError('Invalid record size or count')
    rows=[];t0=None;previous=None
    for i,r in enumerate(R.iter_unpack(rest)):
        seq,sec,ns,status,sync,out,sync2,out2,c,a,b,profile,pad,yc,yc_code,input_code,imola,pad2=r
        if seq!=i or ns>=1_000_000_000 or status>65535 or pad!=b'\0\0' or pad2!=b'\0\0':raise ValueError('Bad record')
        t=sec+ns/1e9
        if previous is not None and t<previous:raise ValueError('Nonmonotonic timestamp')
        previous=t
        if t0 is None:t0=t
        def u32(buf,o):return struct.unpack_from('<I',buf,o)[0]
        w,h=struct.unpack_from('<HH',c,8)
        aw,ah=struct.unpack_from('<HH',a,0x18);bw,bh=struct.unpack_from('<HH',b,0x18)
        ptr=u32(c,0xfc)
        valid=status==65535 and ptr==0x63e34568 and (w,h)==(1920,1080) and (aw,ah)==(w,h) and (bw,bh)==(w,h)
        rows.append(dict(seq=seq,t_s=round(t-t0,6),status=status,valid_candidate=valid,width=w,height=h,profile_ptr=hex(ptr),ctx_depth=u32(c,0x50),ctx_738=u32(c,0x54),ctx_7ac=u32(c,0xc8),ctx_7b0=u32(c,0xcc),ctx_7b4=u32(c,0xd0),resource_depth=a[0x36],resource_format=a[0x2f],copy_depth=b[0x36],copy_format=b[0x2f],resource_equal=a==b,profile=profile.hex(),sync=sync,outsync=out,sync_after=sync2,outsync_after=out2,yc_code=yc_code.hex(),flag_code=input_code[20:24].hex(),imola=imola.hex(),**{f"yc_{addr}_depth{off:02x}":yc[j*60+off] for j,addr in enumerate(("641a1de8","641deed4","641def30","641e5998","64356e58")) for off in (0x36,0x3a)},resource_3a=a[0x3a],copy_3a=b[0x3a]))
    return rows,footer
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('capture',type=Path);p.add_argument('--csv',type=Path);args=p.parse_args()
    rows,footer=decode(read_trace(args.capture))
    print('Records:',len(rows),'Complete:',footer is not None,'Reason:',None if footer is None else footer[2])
    good=[r for r in rows if r['valid_candidate']]
    print('Valid Full HD candidates:',len(good))
    for key in ('ctx_depth','resource_depth','copy_depth','resource_format','copy_format','resource_equal','profile','yc_code','flag_code','imola','resource_3a','copy_3a',*(k for k in (good[0] if good else {}) if k.startswith('yc_') and 'depth' in k)):
        print(key,dict(Counter(r[key] for r in good)))
    print('Distinct sensor/output stamps:',len({r['sync'] for r in good}),len({r['outsync'] for r in good}))
    if args.csv and rows:
        with args.csv.open('w',newline='',encoding='utf-8') as f:
            w=csv.DictWriter(f,fieldnames=rows[0].keys());w.writeheader();w.writerows(rows)
    print('Polling samples are not atomic and are not proof of recording or pixel precision.')
if __name__=='__main__':main()
