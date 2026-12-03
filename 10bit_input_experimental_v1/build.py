from pathlib import Path
import sys, subprocess, hashlib, re
P = Path(__file__).resolve().parent
W = P.parent
K = W / "tools/camera_tests/K2_open_gate"
H = K / "helper"
sha = lambda b: hashlib.sha256(b).hexdigest()
EXPECTED_LOADER = 'b88ca90f7df2c8dbf70ef1cfb5f484ee0e06d37ff7ec76f274981191eb3a105b'
FLAGS = ['-target', 'arm-linux-gnueabi', '-mcpu=cortex_a5-neon-vfp2-vfp3-vfp4', '-marm', '-mno-unaligned-access', '-std=gnu11', '-Os', '-Wall', '-Wextra', '-Werror', '-fPIC', '-shared', '-nostdlib', '-ffreestanding', '-fno-builtin', '-fno-stack-protector', '-fno-asynchronous-unwind-tables', '-fno-unwind-tables', '-fvisibility=hidden', '-fomit-frame-pointer', '-fno-ident', '-Wl,-soname,libJit.so', '-Wl,--no-undefined', '-Wl,-z,now', '-Wl,--build-id=none', '-Wl,-z,max-page-size=4096', '-g0', '-s', '-DLEVEL=1']
def main():
    action = sys.argv[1] if len(sys.argv)==2 else ""
    modes = {"restore":0,"fmt1":1,"fmt2":2,"fmt3":3,"flag0":4,"flag1":5}
    if action not in modes: raise SystemExit("Specify restore, fmt1, fmt2, fmt3, flag0, flag1")
    original = (K / "m3og.py").read_bytes()
    if sha(original) != EXPECTED_LOADER:
        raise SystemExit("Original loader differs from reviewed archive; stopped.")
    subprocess.run([sys.executable, "-m", "ziglang", "version"], check=True)
    v = subprocess.check_output([sys.executable,"-m","ziglang","version"], text=True).strip()
    if v != "0.13.0": raise SystemExit("Zig 0.13.0 required")
    lib = P / f"libJit_10bit_input_experimental_v1_{action}.so"
    subprocess.run([sys.executable, "-m", "ziglang", "cc", *FLAGS, "-DAVC_ACTION=" + str(modes[action]), "m3og.c", "-o", str(lib)], cwd=P, check=True)
    data = lib.read_bytes()
    print(f"Compiled {action}: {len(data)} bytes; ELF header {data[:20].hex()}", flush=True)
    if len(data) < 52 or data[:6] != b"\x7fELF\x01\x01" or data[18:20] != b"\x28\x00" or data[16:18] != b"\x03\x00":
        raise SystemExit("Invalid ARM ELF32 little-endian shared object")
    if len(data) > 65520:
        raise SystemExit(f"Upload size exceeded: {len(data)} > 65520 bytes; excess {len(data)-65520}")
    digest = sha(data)
    text = original.decode("utf-8")
    text,n = re.subn(r'("dump": \()"libJit_m3og_dump.so", "[0-9a-f]{64}"',lambda m:m[1]+f'"{lib.name}", "{digest}"',text)
    if n != 1: raise SystemExit("Cannot locate pinned dump entry")
    # Refuse all other steps in this dedicated loader.
    text = text.replace('choices=sorted(STEPS)', 'choices=["dump"]')
    (H / lib.name).write_bytes(data)
    (K / f"m3og_10bit_input_experimental_v1_{action}.py").write_text(text,encoding="utf-8")
    print(f"Built {len(data)} bytes SHA-256 {digest}")
    print("Offline dry run follows; no camera required.")
    subprocess.run([str(W / ".venv/Scripts/python.exe"), "-I", "-B", str(K / f"m3og_10bit_input_experimental_v1_{action}.py"), "dump", "--dry-run"], check=True)
if __name__ == "__main__": main()
