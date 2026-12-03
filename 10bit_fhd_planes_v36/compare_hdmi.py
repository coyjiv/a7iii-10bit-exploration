"""Compare read-only v32 HDMI snapshots. No camera access."""
import argparse
import re
from pathlib import Path


def sections(path: Path):
    text = path.read_text(encoding="utf-8", errors="replace").replace("\r\n", "\n")
    out = {}
    pattern = r"^== (file|dir) (.*?)\n(.*?)^== end(?: .*?)?$"
    for match in re.finditer(pattern, text, re.M | re.S):
        kind, name, body = match.groups()
        if "hdmi" in name.lower() or name in ("/proc/modules", "/sys/class", "/sys/devices/platform"):
            out[f"{kind} {name}"] = body.rstrip()
    return out


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("snapshots", nargs=3, type=Path,
                        metavar=("DISCONNECTED", "HDMI_IDLE", "HDMI_RECORDING"))
    args = parser.parse_args()
    captures = [(p.parent.name or p.name, sections(p)) for p in args.snapshots]
    keys = sorted(set().union(*(data for _, data in captures)))
    changed = 0
    for key in keys:
        values = [data.get(key, "<missing>") for _, data in captures]
        if len(set(values)) == 1:
            continue
        changed += 1
        print(f"\n=== CHANGED {key} ===")
        for (label, _), value in zip(captures, values):
            print(f"--- {label} ---")
            print(value[:12000])
            if len(value) > 12000:
                print("<truncated>")
    print(f"\nChanged HDMI-related sections: {changed}")
    if not changed:
        print("No exposed HDMI state changed; this does not prove pixel precision.")


if __name__ == "__main__":
    main()
