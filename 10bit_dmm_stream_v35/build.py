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
    (P / "build_ok.txt").unlink(missing_ok=True)
    (K / "m3og_10bit_dmm_stream_v35.py").unlink(missing_ok=True)
    original = (K / "m3og.py").read_bytes()
    if sha(original) != EXPECTED_LOADER:
        raise SystemExit("Original loader differs from reviewed archive; stopped.")
    subprocess.run([sys.executable, "-m", "ziglang", "version"], check=True)
    v = subprocess.check_output([sys.executable,"-m","ziglang","version"], text=True).strip()
    if v != "0.13.0": raise SystemExit("Zig 0.13.0 required")
    lib = P / "libJit_10bit_dmm_stream_v35.so"
    subprocess.run([sys.executable, "-m", "ziglang", "cc", *FLAGS, "m3og.c", "-o", str(lib)], cwd=P, check=True)
    data = lib.read_bytes()
    print(f"Compiled {len(data)} bytes; ELF header {data[:20].hex()}", flush=True)
    if not 0 < len(data) <= 65520 or data[:6] != b"\x7fELF\x01\x01" or data[18:20] != b"\x28\x00":
        raise SystemExit("Invalid ARM ELF or upload size")
    digest = sha(data)
    text = original.decode("utf-8")
    text,n = re.subn(r'("dump": \()"libJit_m3og_dump.so", "[0-9a-f]{64}"',lambda m:m[1]+f'"{lib.name}", "{digest}"',text)
    if n != 1: raise SystemExit("Cannot locate pinned dump entry")
    # Refuse all other steps in this dedicated loader.
    text = text.replace('choices=sorted(STEPS)', 'choices=["dump"]')
    legacy = "53e76a51307d314770ee90eaf622b78d856f6aca948e8b688eb2deb6c64e0367"
    text = text.replace(
        'PINNED = {sha for _n, sha, _w, _t in STEPS.values()}',
        'PINNED = {sha for _n, sha, _w, _t in STEPS.values()} | {"' + legacy + '"}'
    )
    (H / lib.name).write_bytes(data)
    (K / "m3og_10bit_dmm_stream_v35.py").write_text(text,encoding="utf-8")
    print(f"Built {len(data)} bytes SHA-256 {digest}")
    print("Offline dry run follows; no camera required.")
    subprocess.run([str(W / ".venv/Scripts/python.exe"), "-I", "-B", str(K / "m3og_10bit_dmm_stream_v35.py"), "dump", "--dry-run"], check=True)
    (P / "build_ok.txt").write_text(f"{digest}\n", encoding="ascii")
if __name__ == "__main__": main()
