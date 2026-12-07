"""Copy CVAT export ZIPs to a new folder with the account e-mail removed from <owner>/<assignee>.
Task names, frame numbers and labels are kept byte-for-byte; the input folder is never modified.
usage: python scrub_exports.py <in_dir> <out_dir>"""
import re, sys, zipfile
from pathlib import Path

src, dst = Path(sys.argv[1]), Path(sys.argv[2])
dst.mkdir(parents=True, exist_ok=True)
for z in sorted(src.glob("*.zip")):
    out = dst / z.name
    if out.exists():
        sys.exit(f"refusing to overwrite {out}")
    with zipfile.ZipFile(z) as zi, zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as zo:
        for n in zi.namelist():
            data = zi.read(n)
            if n.endswith(".xml"):
                x = data.decode("utf-8")
                x, k = re.subn(r"<email>[^<]*</email>", "<email></email>", x)
                data = x.encode("utf-8")
                print(f"{z.name}: {n} e-mail fields cleared: {k}")
            zo.writestr(n, data)
