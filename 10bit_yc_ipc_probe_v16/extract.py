"""Extract v16 pixel samples; evaluate packing hypotheses, not effective sensor depth."""
import argparse, collections, hashlib, json, math, re, zipfile
from pathlib import Path

HEADER = re.compile(r'^== V16 pixels extent (0x[0-9a-f]+) base (0x[0-9a-f]+) offset (0x[0-9a-f]+) round ([01]) grade ([12]) len (0x[0-9a-f]+)$')
ROW = re.compile(r'^(0x[0-9a-f]+) ([0-9a-f]{128})$')
NAMES = ['dmm_info','ma_memspace_info','dmm_units','dmm_units2','dmm_extents','dmm_reserve','dmm_rule']

def corr(a,b):
    n=len(a)
    if n<2 or n!=len(b): return None
    sx=sum(a); sy=sum(b); xx=n*sum(x*x for x in a)-sx*sx; yy=n*sum(y*y for y in b)-sy*sy
    if xx<=0 or yy<=0: return None
    return round((n*sum(x*y for x,y in zip(a,b))-sx*sy)/math.sqrt(xx*yy),5)

def stats(values):
    h=collections.Counter(values); n=len(values)
    return {'min':min(values),'max':max(values),'distinct':len(h),'entropy_bits':round(-sum((c/n)*math.log2(c/n) for c in h.values()),4),'adjacent_corr':corr(values[:-1],values[1:]),'lag_1920_corr':corr(values[:-1920],values[1920:]),'mod4_counts':[sum(c for k,c in h.items() if k%4==r) for r in range(4)]}

def analyze(data):
    b=list(data); w=[data[i]|data[i+1]<<8 for i in range(0,len(data)-1,2)]
    packed=[]; raw10=[]
    for i in range(0,len(data)-4,5):
        x=int.from_bytes(data[i:i+5],'little'); packed.extend((x>>(10*j))&1023 for j in range(4))
        raw10.extend((data[i+j]<<2)|((data[i+4]>>(2*j))&3) for j in range(4))
    return {'u8':stats(b),'u16le':stats(w),'u16le_lsb10':stats([x&1023 for x in w]),'u16le_msb10':stats([x>>6 for x in w]),'u16le_all_high6_zero_fraction':round(sum(x<=1023 for x in w)/len(w),5),'u16le_all_low6_zero_fraction':round(sum((x&63)==0 for x in w)/len(w),5),'packed10_le_hypothesis':stats(packed),'raw10_4plus1_hypothesis':stats(raw10),'all_bytes_equal':len(set(data))==1}

def extract(text,out):
    report={'complete_log':'== done, bytes before this line:' in text,'snapshots':{},'samples':[],'rejected':[],'repeat_comparison':[],'refs':[], 'depth':'UNDETERMINED: layout, ownership and effective bit depth require independent confirmation'}
    for name in NAMES:
        m=re.search(r'^== DMM snapshot /proc/udm/'+name+r'\n(.*?)^== end DMM snapshot (eof|cap|read_error|open_error) (0x[0-9a-f]+)\s*$',text,re.M|re.S)
        if not m:report['snapshots'][name]={'status':'missing_or_truncated'};continue
        body,status,num=m.groups();(out/(name+'.txt')).write_text(body,encoding='utf-8');report['snapshots'][name]={'status':status,'reported_bytes_or_error':int(num,16)}
    lines=text.splitlines(); seen={}; i=0
    while i<len(lines):
        m=HEADER.fullmatch(lines[i]); i+=1
        if not m:continue
        extent,base,offset,rd,grade,size=[int(x,16) if x.startswith('0x') else int(x) for x in m.groups()]
        key=(extent,base,offset,rd); data=bytearray(); valid=size==8192 and base>=0x1d000000 and base<0x1e3c6800 and (base-0x1d000000)%0x1fa400==0 and offset in (0,0x7e900,0xfd200)
        while i<len(lines) and (r:=ROW.fullmatch(lines[i])):
            if int(r[1],16)!=len(data) or len(data)>=8192:valid=False
            if len(data)<8192:data.extend(bytes.fromhex(r[2]))
            i+=1
        end=i<len(lines) and lines[i]=='== end V16 pixels'
        if end:i+=1
        if not valid or not end or len(data)!=size or key in seen:
            report['rejected'].append({'key':key,'bytes':len(data),'end_marker':end});continue
        data=bytes(data); seen[key]=data; name=f'pixel_{extent:04x}_{base:08x}_{offset:06x}_r{rd}.bin';(out/name).write_bytes(data)
        report['samples'].append({'file':name,'extent':extent,'base':base,'offset':offset,'round':rd,'grade':grade,'sha256':hashlib.sha256(data).hexdigest(),'metrics':analyze(data)})
    for (extent,base,offset,rd),a in seen.items():
        if rd==0 and (b:=seen.get((extent,base,offset,1))) is not None:
            report['repeat_comparison'].append({'extent':extent,'base':base,'offset':offset,'changed_bytes':sum(x!=y for x,y in zip(a,b)),'total':len(a),'byte_corr':corr(a,b)})
    report['refs']=[x for x in lines if x.startswith('V16 REF ') or x.startswith('V16 refs ')]
    report['allocation_log']=[x for x in lines if x.startswith(('V16 extent ','V16 selected ','V16 refused:','V16 discarded:','V16 pixel read failed','V16 nanosleep'))]
    return report

def main():
    p=argparse.ArgumentParser();p.add_argument('dump',type=Path);p.add_argument('--out',type=Path,default=Path('v16_extracted'));a=p.parse_args()
    if zipfile.is_zipfile(a.dump):
        with zipfile.ZipFile(a.dump) as z:
            names=[n for n in z.namelist() if n.rsplit('/',1)[-1]=='m3og_result.txt']
            if len(names)!=1:raise ValueError('expected one m3og_result.txt')
            text=z.read(names[0]).decode(errors='replace')
    else:text=a.dump.read_text(errors='replace')
    a.out.mkdir(parents=True,exist_ok=True);r=extract(text,a.out);(a.out/'summary.json').write_text(json.dumps(r,indent=2));print(f"{len(r['samples'])} complete samples; {len(r['rejected'])} rejected; {len(r['repeat_comparison'])} repeat pairs. {r['depth']}")
if __name__=='__main__':main()
