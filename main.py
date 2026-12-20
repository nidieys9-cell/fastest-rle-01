import os
from itertools import groupby

indir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
outdir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
name = os.listdir(indir)[0]
with open(os.path.join(indir, name), "rb") as f:
    data = f.read().strip()
out = b"".join(bytes([k]) + str(len(list(g))).encode() for k, g in groupby(data))
with open(os.path.join(outdir, name[:-3] + ".out"), "wb") as f:
    f.write(out)
