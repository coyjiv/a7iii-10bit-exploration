import hashlib,json,sys
from pathlib import Path
p=Path(sys.argv[1]); expected=json.loads(Path(__file__).with_name("expected.json").read_text())
ok=True
for name,r in expected.items():
    f=p/name
    if not f.is_file(): print(name,"MISSING"); ok=False; continue
    b=f.read_bytes(); good=len(b)==r["length"] and hashlib.sha256(b).hexdigest()==r["sha256"]
    print(name,len(b),"MATCH" if good else "DIFFERS"); ok &= good
sys.exit(0 if ok else 1)
