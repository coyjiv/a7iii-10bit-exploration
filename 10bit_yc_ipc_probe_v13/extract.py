"""Summarize v13 output without treating candidate fields as bit depth evidence."""
import sys, re, zipfile, json, hashlib
from pathlib import Path

def summarize(text):
    result={'queue_reads':[], 'input_candidates':[], 'origin_candidates':[], 'scan_totals':[], 'diagnostics':[], 'complete':bool(re.search(r'^== done, bytes before this line:',text,re.M)), 'depth_conclusion':'UNDETERMINED: configuration candidates alone do not establish pixel precision.'}
    for line in text.splitlines():
        if line.startswith('KREAD '): result['queue_reads'].append(line)
        elif line.startswith('KDATA '):
            _,tag,hexdata=line.split(); data=bytes.fromhex(hexdata)
            result.setdefault('queue_data',{})[tag]={'size':len(data),'hex':data.hex(),'sha256':hashlib.sha256(data).hexdigest()}
        elif line.startswith('CANDIDATE ctx '): result['input_candidates'].append(line)
        elif line.startswith('PAYLOAD addr '): result['origin_candidates'].append(line)
        elif line.startswith(('PROBE pages ','ORIGIN pages ')): result['scan_totals'].append(line)
        elif line.startswith(('KMEM ','QUEUE ','CALLBACK ','ORIGIN REFUSED','PROBE REFUSED')): result['diagnostics'].append(line)
    return result

if __name__=='__main__':
    p=Path(sys.argv[1]); out=Path(sys.argv[2]) if len(sys.argv)>2 else p.parent/'probe_v13_summary.json'
    if zipfile.is_zipfile(p):
        with zipfile.ZipFile(p) as z:
            names=[n for n in z.namelist() if n.rsplit('/',1)[-1]=='m3og_result.txt']
            if len(names)!=1: raise ValueError('Expected one m3og_result.txt')
            text=z.read(names[0]).decode(errors='replace')
    else: text=p.read_text(errors='replace')
    report=summarize(text); out.write_text(json.dumps(report,indent=2),encoding='utf-8'); print(json.dumps(report,indent=2))
