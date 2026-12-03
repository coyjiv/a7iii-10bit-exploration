"""Decode VBB probe trace offline. Never dereferences candidate pointers."""
import argparse,csv,struct,zipfile,re
from pathlib import Path
from collections import Counter
H=struct.Struct('<12I'); R=struct.Struct('<8I304s60s60s6s2s1764s256s256s16s48s48s'); F=struct.Struct('<4I')
EXPECTED=(0x314c4d49,1,2852,64,1000000000,0x64134e84,0x64193c60,0x641dd308,0x63e3458d,0x6435643c,0x64356064,0)
def read_trace(p):
    if p.suffix.lower()=='.zip':
        with zipfile.ZipFile(p) as z:
            blobs=[z.read(n) for n in z.namelist() if n.rsplit('/',1)[-1]=='m3og_result.txt' and z.getinfo(n).file_size<=900*1024]
        blobs=[b for b in blobs if b'== live_binary\n' in b.replace(b'\r\n',b'\n')]
        if len(blobs)!=1: raise ValueError('Need exactly one collect result')
        raw=blobs[0]
    else: raw=p.read_bytes()
    if raw.startswith(b'IML1'):return raw
    m=re.search(rb'^== live_binary\r?\n(.*?)^== end\r?$',raw,re.M|re.S)
    if not m:raise ValueError('No live_binary section')
    return bytes.fromhex(m.group(1).decode('ascii'))
def decode(raw):
    if len(raw)<H.size or H.unpack_from(raw)!=EXPECTED:raise ValueError('Bad VBB header')
    rest=raw[H.size:]; footer=None
    if len(rest)>=F.size and (len(rest)-F.size)%R.size==0:
        f=F.unpack_from(rest,len(rest)-F.size)
        if f[0]==0x31454d49 and f[1]==(len(rest)-F.size)//R.size and f[2]<=7 and f[3]==0:footer=f;rest=rest[:-F.size]
    if len(rest)%R.size or len(rest)//R.size>64:raise ValueError('Invalid record size or count')
    rows=[]; blocks=[]; prev=-1; t0=None
    for i,r in enumerate(R.iter_unpack(rest)):
        seq,sec,ns,status,sync,out,sync2,out2,c,a,b,profile,pad,prefix,around_a,around_b,parent,imola,glob=r
        t=sec+ns/1e9
        if seq!=i or ns>=1000000000 or status>16383 or pad!=b'\0\0' or t<prev:raise ValueError('Bad record')
        prev=t
        if t0 is None:t0=t
        u=lambda x,o:struct.unpack_from('<I',x,o)[0]
        w,h=struct.unpack_from('<HH',c,8)
        ptr=u(c,0xfc)
        valid=status==16383 and ptr==0x63e34568 and (w,h)==(1920,1080) and a[0x18:0x1c]==c[8:12] and b[0x18:0x1c]==c[8:12]
        rows.append(dict(seq=i,t_s=round(t-t0,6),status=status,valid=valid,profile=profile.hex(),depth=u(c,0x50),format_7ac=u(c,0xc8),format_7b0=u(c,0xcc),format_7b4=u(c,0xd0),resource_depth=a[0x36],copy_depth=b[0x36],sync=sync,outsync=out,frames=struct.unpack_from("<H",c,0x806-0x6e4)[0],parent=parent.hex(),imola=imola.hex(),imola_branch=imola[4],imola_width=struct.unpack_from("<H",imola,16)[0],imola_height=struct.unpack_from("<H",imola,18)[0],imola_depth=imola[20],imola_chroma=imola[21],imola_ebcld=imola[24],imola_ebccd=imola[25],global_config=glob.hex(),candidate_payload_matches=(imola[16:26] in (bytes.fromhex("80073804000101030507"),bytes.fromhex("80073804010201030406"))), imola_config=({bytes.fromhex("000101030507"):"stock",bytes.fromhex("010201030404"):"10bit_44",bytes.fromhex("010201030406"):"10bit_46"}.get(imola[20:26],"other"))))
        if valid:blocks.append((prefix+c,around_a,around_b))
    return rows,blocks,footer
def candidates(blocks):
    if not blocks:return []
    result=[]
    for j,(name,base) in enumerate((('ctx',0x641347a0),('resource_area',0x64193be4),('copy_area',0x641dd280))):
        for off in range(0,len(blocks[0][j])-3,4):
            values=[struct.unpack_from('<I',b[j],off)[0] for b in blocks]; counts=Counter(values)
            # Only report changing words; addresses are heuristic, not verified pointers.
            if len(counts)<2:continue
            plausible=sum(1 for v in values if v%4==0 and 0x62e68000<=v<0x648c6000)
            result.append(dict(block=name,address=hex(base+off),offset=hex(off),distinct=len(counts),first=hex(values[0]),last=hex(values[-1]),reserved_like=plausible,samples=len(values),common=' '.join(f'{v:08x}:{n}' for v,n in counts.most_common(6))))
    return result
def write(path,rows,fields=None):
    with path.open('w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=fields or (list(rows[0]) if rows else ['empty']));w.writeheader();w.writerows(rows)
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('capture',type=Path);p.add_argument('--out',type=Path,default=Path('vbb_analysis'));a=p.parse_args()
    rows,blocks,footer=decode(read_trace(a.capture));a.out.mkdir(parents=True,exist_ok=True)
    write(a.out/'samples.csv',rows); changes=candidates(blocks);write(a.out/'changing_words.csv',changes)
    print('Samples',len(rows),'valid',len(blocks),'complete',footer is not None,'footer',footer,'changing words',len(changes))
    print('Imola object address is inferred from the ARM caller; confirm payload and branch from samples. No proof of input pixel precision.')
if __name__=='__main__':main()
