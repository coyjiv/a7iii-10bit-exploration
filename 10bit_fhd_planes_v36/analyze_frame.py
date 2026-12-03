"""Analyze guarded v35 framebuffer samples offline."""
import argparse, collections, math, re, struct
from pathlib import Path

HEAD=re.compile(r"^== FRAME pixels base (0x[0-9a-f]+) offset (0x[0-9a-f]+) round (\d+) extent (0x[0-9a-f]+) relation (0x[0-9a-f]+) len (0x[0-9a-f]+)$")
def ent(data):
    c=collections.Counter(data);n=len(data)
    return -sum((v/n)*math.log2(v/n) for v in c.values())
def parse(path):
    lines=path.read_text(encoding='utf-8',errors='replace').splitlines();out={};i=0
    while i<len(lines):
        m=HEAD.match(lines[i])
        if not m:i+=1;continue
        base,off,rnd,ext,rel,size=m.groups();data=bytearray();i+=1
        while i<len(lines) and lines[i]!='== end FRAME pixels':
            x=re.match(r'^0x[0-9a-f]{8} ([0-9a-f]+)$',lines[i])
            if x:data.extend(bytes.fromhex(x.group(1)))
            i+=1
        if len(data)!=int(size,16):raise ValueError('short frame sample')
        out[(base,off,int(rnd))]=bytes(data);i+=1
    return out
def pc(n,d):return 100*n/d if d else 0
def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('capture',type=Path);a=ap.parse_args();s=parse(a.capture)
    if not s:raise SystemExit('No complete FRAME samples')
    for key in sorted(s):
        d=s[key];w=struct.unpack('<%dH'%(len(d)//2),d)
        print(f'{key}: entropy={ent(d):.3f} unique={len(set(d))} '
              f'low2zero={pc(sum((x&3)==0 for x in w),len(w)):.2f}% '
              f'low6zero={pc(sum((x&63)==0 for x in w),len(w)):.2f}% '
              f'low8zero={pc(sum((x&255)==0 for x in w),len(w)):.2f}% '
              f'<=1023={pc(sum(x<=1023 for x in w),len(w)):.2f}%')
    print('Temporal changes:')
    for base,off in sorted({(b,o) for b,o,_ in s}):
        if (base,off,0) in s and (base,off,1) in s:
            x=s[base,off,0];y=s[base,off,1];n=sum(a!=b for a,b in zip(x,y))
            print(f'{base}+{off}: {n}/{len(x)} = {pc(n,len(x)):.2f}%')
if __name__=='__main__':main()
