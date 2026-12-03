from pathlib import Path
import hashlib, re, subprocess, sys, struct
P = Path(__file__).resolve().parent
W = P.parent
K = W / 'tools/camera_tests/K2_open_gate'
H = K / 'helper'
sha = lambda b: hashlib.sha256(b).hexdigest()
EXPECTED_LOADER = 'b88ca90f7df2c8dbf70ef1cfb5f484ee0e06d37ff7ec76f274981191eb3a105b'
MODES = ('arm','collect','clear')
FLAGS = ['-target','arm-linux-gnueabi','-mcpu=cortex_a5-neon-vfp2-vfp3-vfp4','-marm','-mno-unaligned-access','-std=gnu11','-Os','-Wall','-Wextra','-Werror','-Wno-unused-function','-fPIC','-shared','-nostdlib','-ffreestanding','-fno-builtin','-fno-stack-protector','-fno-asynchronous-unwind-tables','-fno-unwind-tables','-fvisibility=hidden','-fomit-frame-pointer','-fno-ident','-Wl,-soname,libJit.so','-Wl,--no-undefined','-Wl,-z,now','-Wl,--build-id=none','-Wl,-z,max-page-size=4096','-g0','-s','-DLEVEL=1']
def loader_path(mode): return K / f'm3og_live_capture_v1_{mode}.py'
def validate_elf(data):
    if not 52 <= len(data) <= 65520 or data[:6] != b'\x7fELF\x01\x01' or struct.unpack_from('<HH',data,16)!=(3,40):
        raise SystemExit('Invalid ARM shared ELF or upload size')
def main():
    for mode in MODES: loader_path(mode).unlink(missing_ok=True)
    original=(K/'m3og.py').read_bytes()
    if sha(original)!=EXPECTED_LOADER: raise SystemExit('Original loader differs from reviewed archive; stopped.')
    v=subprocess.check_output([sys.executable,'-m','ziglang','version'],text=True).strip()
    print(v,flush=True)
    if v!='0.13.0': raise SystemExit('Zig 0.13.0 required')
    built=[]
    for i,mode in enumerate(MODES,1):
        lib=P/f'libJit_live_capture_v1_{mode}.so'
        subprocess.run([sys.executable,'-m','ziglang','cc',*FLAGS,f'-DLIVE_MODE={i}','m3og.c','-o',str(lib)],cwd=P,check=True)
        data=lib.read_bytes();validate_elf(data);digest=sha(data)
        text,n=re.subn(r'("dump": \()"libJit_m3og_dump.so", "[0-9a-f]{64}"',lambda m:m[1]+f'"{lib.name}", "{digest}"',original.decode('utf-8'))
        if n!=1: raise SystemExit('Cannot locate pinned dump entry')
        text=text.replace('choices=sorted(STEPS)','choices=["dump"]')
        if mode=='arm': text=text.replace('read-only dump: facts, logs, where av-cam is, what the design\'s bytes hold, the tables, the refresh loop\'s state','LIVE ARM: starts bounded read-only sampling process; not an instruction hook')
        (H/lib.name).write_bytes(data);loader_path(mode).write_text(text,encoding='utf-8')
        print(f'Built {mode}: {len(data)} bytes SHA-256 {digest}',flush=True)
        subprocess.run([str(W/'.venv/Scripts/python.exe'),'-I','-B',str(loader_path(mode)),'dump','--dry-run'],check=True)
        built.append(mode)
    (P/'build_ok.txt').write_text('\n'.join(built)+'\n',encoding='ascii')
if __name__=='__main__':
    (P/'build_ok.txt').unlink(missing_ok=True)
    main()
