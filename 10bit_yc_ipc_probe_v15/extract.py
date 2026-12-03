"""Extract v15 DMM snapshots and highlight possible video allocations."""
import argparse, json, re, zipfile
from pathlib import Path
NAMES = ['dmm_info','ma_memspace_info','dmm_units','dmm_units2','dmm_extents','dmm_reserve','dmm_rule']
def extract(text, out):
    report={'complete_log':'== done, bytes before this line:' in text,'snapshots':{},'depth':'UNDETERMINED: no validated pixel samples'}
    for name in NAMES:
        m=re.search(r'^== DMM snapshot /proc/udm/'+name+r'\n(.*?)^== end DMM snapshot (eof|cap|read_error|open_error) (0x[0-9a-f]+)\s*$',text,re.M|re.S)
        if not m:
            report['snapshots'][name]={'status':'missing_or_truncated'};continue
        body,status,num=m.groups(); count=int(num,16)
        (out/(name+'.txt')).write_text(body,encoding='utf-8')
        candidates=[line for line in body.splitlines() if re.search(r'video|imola|avc|vbb|yuv|frame|encod|codec|yc|1920|3840|1080|2160',line,re.I)]
        report['snapshots'][name]={'status':status,'reported_bytes_or_error':count,'candidate_lines':candidates[:150]}
    return report
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('dump',type=Path);p.add_argument('--out',type=Path,default=Path('v15_extracted'));a=p.parse_args()
    if zipfile.is_zipfile(a.dump):
        with zipfile.ZipFile(a.dump) as z:
            names=[n for n in z.namelist() if n.rsplit('/',1)[-1]=='m3og_result.txt']
            if len(names)!=1:raise ValueError('expected one m3og_result.txt')
            text=z.read(names[0]).decode(errors='replace')
    else:text=a.dump.read_text(errors='replace')
    a.out.mkdir(parents=True,exist_ok=True);r=extract(text,a.out);(a.out/'summary.json').write_text(json.dumps(r,indent=2));print(json.dumps(r,indent=2))
