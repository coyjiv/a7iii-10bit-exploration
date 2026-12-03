"""Offline, conditional model of Imola memory requirements for the captured mode.
No camera access, no writes. Only supports the observed geometry and mode fields.
The 80114E30/80114E78 accumulator interpretation and DMM size mapping are
inferences, not execution of the firmware or proof of runtime allocation.
"""
import argparse, collections, hashlib, re, struct, zipfile
from pathlib import Path

HASHES = {
    'av-cam.bin':'e1b0f84e8323005a34b43de6dd0083fca712d2c654f0d9716512e0a54631bbe7',
    'vcd_firmware.bin':'18b06ba859d7849c702b3d77c9e86c9141f29b70c0989aa036758dc8f1c09cb2',
    'DmmConfig.bin':'3de50aead57d7ceb4d39e0ba75073d0c8c316707d65cbeb42c46faa326685262',
}
def align(x,n): return (x+n-1)//n*n

def calc(chroma,ld,cd):
    # Fixed capture: 3840x2160, CodecType 1, PredMode 3, payload+0xb=1.
    # 801142E0, 801148B4, 801145B4, 80114734.
    assert chroma in (1,2) and ld in (4,5) and cd in (4,6,7)
    w,h=3840,2160
    full=align(w,64)*align(h,16)
    half=full//2
    cd0=align(full//2,256) if cd in (6,7) else align(3*full//4,384)
    cd1=cd0 if chroma==2 else (align(full//4,256) if cd in (6,7) else align(3*(full//2)//4,384))
    ld0=align(3*half//4,768)
    ld1=ld0 if chroma==2 else align(3*(half//2)//4,768)
    # 8 CD buffers per group, 4 LD buffers per group (80114504..80114510).
    # Inferred multiply-accumulate semantics of vendor SPECIAL 0x1c opcode.
    main=align(8*(cd0+cd1)+4*(ld0+ld1)+1024,32768)
    tile=align((w//16+3)//4,4)*((h//16+3)//4)*256
    aux=align(tile*8+align(tile//4,512)*8+align(align(w//16,4)*align(h//16,4)*2,512)*2,32768)
    return main,aux

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('firmware',type=Path);p.add_argument('capture',type=Path);a=p.parse_args()
    with zipfile.ZipFile(a.firmware) as z: data={n:z.read(n) for n in HASHES}
    for n,b in data.items():
        if hashlib.sha256(b).hexdigest()!=HASHES[n]:raise SystemExit('Unexpected firmware: '+n)
    arm=data['av-cam.bin'];mips=data['vcd_firmware.bin'];dmm=data['DmmConfig.bin']
    t=arm[0x8729d8:0x8729d8+6720];avc=arm[0x86e054:0x86e054+14900]
    with zipfile.ZipFile(a.capture) as z:
        ts=[z.read(n) for n in z.namelist() if n.endswith('/mem_imola_table_v1_0x63e389d8.bin')]
        traces=[z.read(n) for n in z.namelist() if n.endswith('/m3og_result.txt')]
    if len(ts)!=1 or ts[0]!=t:raise SystemExit('Imola table mismatch')
    matches=[re.search(rb'^== live_binary\r?\n(.*?)^== end\r?$',b,re.M|re.S) for b in traces];matches=[m for m in matches if m]
    if len(matches)!=1:raise SystemExit('Expected one live trace')
    raw=bytes.fromhex(matches[0].group(1).decode('ascii'))
    h=struct.Struct('<12I');r=struct.Struct('<8I304s60s60s6s2s1764s256s256s16s48s48s')
    expected=(0x314c4d49,1,2852,64,1000000000,0x64134e84,0x64193c60,0x641dd308,0x63e3458d,0x6435643c,0x64356064,0)
    if h.unpack_from(raw)!=expected or len(raw)!=48+64*r.size+16 or struct.unpack_from('<4I',raw,len(raw)-16)!=(0x31454d49,64,0,0):raise SystemExit('Unexpected trace structure')
    payloads=collections.Counter()
    for i,row in enumerate(r.iter_unpack(raw[48:-16])):
        if row[0]!=i or row[3]!=16383:raise SystemExit('Incomplete record')
        obj=row[-2];payloads[(obj[4],obj[16:30].hex())]+=1
    if payloads!=collections.Counter({(0,'000f700800010103050700010000'):64}):raise SystemExit(f'Unexpected capture payload {payloads}')
    assert t[13*40+28:13*40+34]==bytes.fromhex('000101030507')
    assert avc[13*100+0x25:13*100+0x2b]==bytes.fromhex('642901000507')
    jt=struct.unpack_from('<8I',mips,0x19563c);assert jt[4]==jt[5]==0x80114a9c
    jt=struct.unpack_from('<8I',mips,0x1955fc);assert jt[6]==jt[7]==0x801145e4 and jt[4]==0x801146c8
    jt=struct.unpack_from('<8I',mips,0x19561c);assert jt[4]==jt[5]==0x80114848
    pairs=collections.Counter((t[i*40+32],t[i*40+33]) for i in range(168) if t[i*40+28]==1)
    avpairs=collections.Counter((avc[i*100+0x29],avc[i*100+0x2a]) for i in range(148) if avc[i*100+0x28]==1)
    assert pairs==avpairs=={(4,4):18,(4,6):5}
    assert struct.unpack_from('<4I',dmm,0x12488)==(0x36f,0,0x4b1,0xffffffff)
    assert struct.unpack_from('<4I',dmm,0x12498)==(0x370,0,0x4b2,0xffffffff)
    assert struct.unpack_from('<4I',dmm,0x124a8)==(0x371,0,0x4b3,0xffffffff)
    assert struct.unpack_from('<2I',dmm,0xf9e0)==(0x4b1,0x6400000)
    assert struct.unpack_from('<2I',dmm,0xf094)==(0x4b2,0x600000)
    assert struct.unpack_from('<2I',dmm,0xfa08)==(0x4b3,0x6400000)
    print('Firmware SHA-256: verified (3 files); RAM table: 6720/6720 identical; capture: 64/64')
    print('10-bit EBC pairs:',dict(pairs));print('DMM inferred capacity: main 100 MiB; auxiliary 6 MiB; third 100 MiB')
    for name,c,l,d in [('stock',1,5,7),('10bit 4/4',2,4,4),('10bit 4/6',2,4,6)]:
        m,x=calc(c,l,d);print(f'{name:12s} main {m:9d} bytes ({m/2**20:.5f} MiB), aux {x:8d} bytes ({x/2**20:.5f} MiB)')
    assert calc(1,5,7)==(68452352,5373952)
    assert calc(2,4,4)==(124420096,5373952)
    assert calc(2,4,6)==(91258880,5373952)
    print('MODEL ONLY: actual channel branch, capacities and input pixel format not confirmed. No patch generated.')
if __name__=='__main__':main()
