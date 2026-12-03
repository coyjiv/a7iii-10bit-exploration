import sys,zipfile,hashlib,json,struct
from pathlib import Path
m=json.loads(Path(__file__).with_name('expected.json').read_text())['logger_gate_code']
with zipfile.ZipFile(sys.argv[1]) as z:
 def read(name):
  hits=[n for n in z.namelist() if n.rsplit('/',1)[-1].lower()==name.lower()]
  if len(hits)!=1: raise ValueError('Missing or ambiguous '+name)
  return z.read(hits[0])
 code=read('mem_logger_gate_code_0x639fd180.bin')
 if len(code)!=m['size'] or hashlib.sha256(code).hexdigest()!=m['sha256']: raise SystemExit('Code mismatch')
 b=read('mem_logger_context_0x64382a44.bin')
 if len(b)!=0x1940: raise SystemExit('Context length mismatch')
 for label,off in [('global inhibit',0x1908),('gate A (level 2)',0x1814),('gate B (level 2)',0x187c),('channel 0x57 route',0x57*24+2),('channel 0x68 route',0x68*24+2)]:
  print(f'{label}: VA 0x{0x64382a44+off:08x} = {b[off]:02x}')
 print('init flag:',read('mem_logger_init_flag_0x64384354.bin').hex())
 for c in (0x57,0x68): print(f'channel {c:02x}:',b[c*24:c*24+24].hex())
