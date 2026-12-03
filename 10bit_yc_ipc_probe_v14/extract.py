"""Extract complete DMM sources from a v14 dump. Reject truncated or malformed blocks."""
import argparse, hashlib, json, re, zipfile
from pathlib import Path

TARGETS = {'/usr/kmod/dmm.ko': 'dmm.ko', '/setting/DmmConfig.bin': 'DmmConfig.bin'}

def extract(text, out):
    report = {'complete_log': '== done, bytes before this line:' in text, 'files': {}, 'depth_conclusion': 'UNDETERMINED: no validated pixel buffer sampled.'}
    for src, name in TARGETS.items():
        block = text.split('== boot source '+src+'\n', 1)
        if len(block) != 2:
            report['files'][name] = {'status':'missing'}; continue
        block = block[1].split('== boot source ', 1)[0]
        header = re.search(r'^mode (0x[0-9a-f]+) size (0x[0-9a-f]+) (0x[0-9a-f]+)$', block, re.M)
        window = re.search(r'^range (0x[0-9a-f]+) (0x[0-9a-f]+)$',block,re.M)
        body = re.search(r'^== boot hex\n(.*?)^== end boot hex bytes (0x[0-9a-f]+) (eof|partial)[^\n]*$',block,re.M|re.S)
        try:
            if not header or not window or not body: raise ValueError('missing complete block')
            size = (int(header[2],16)<<32)+int(header[3],16)
            start, cap = (int(x,16) for x in window.groups())
            data=bytearray()
            for line in body[1].splitlines():
                m=re.fullmatch(r'(0x[0-9a-f]+) ([0-9a-f]+)',line)
                if not m or int(m[1],16)!=len(data): raise ValueError('bad offset or hex row')
                data.extend(bytes.fromhex(m[2]))
            if start!=0 or len(data)!=size or len(data)!=cap or len(data)!=int(body[2],16) or body[3]!='eof': raise ValueError('incomplete source')
            if name.endswith('.ko') and (data[:6]!=b'\x7fELF\x01\x01' or data[16:20]!=b'\x01\x00\x28\x00'): raise ValueError('not ARM ELF relocatable')
            (out/name).write_bytes(data)
            report['files'][name]={'status':'complete','bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()}
        except ValueError as e: report['files'][name]={'status':'rejected','reason':str(e)}
    return report

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('dump',type=Path);p.add_argument('--out',type=Path,default=Path('v14_extracted'));a=p.parse_args()
    if zipfile.is_zipfile(a.dump):
        with zipfile.ZipFile(a.dump) as z:
            names=[n for n in z.namelist() if n.rsplit('/',1)[-1]=='m3og_result.txt']
            if len(names)!=1: raise ValueError('expected one m3og_result.txt')
            text=z.read(names[0]).decode(errors='replace')
    else: text=a.dump.read_text(errors='replace')
    a.out.mkdir(parents=True,exist_ok=True)
    r=extract(text,a.out);(a.out/'summary.json').write_text(json.dumps(r,indent=2));print(json.dumps(r,indent=2))
