#!/usr/bin/env python
# USAGE: build <spec>

# Python modules
import json
import os
import shutil
import sys
import tarfile
from pathlib import Path


def build(spath):
    with Path(spath).open() as f:
        spec = json.load(f)
    pkg = spec["name"]
    version = os.environ.get("CI_COMMIT_SHA")
    src_prefix = spec["src_prefix"]
    dst_prefix = spec["dst_prefix"].removeprefix("/")
    dist_path = Path("dist") / f"{pkg}@{version}.tar.bz2"
    tmp_path = f"{dist_path}.tmp"
    tf = tarfile.open(tmp_path, "w:bz2")
    src_p = Path("src", src_prefix)
    pl = len(str(src_p)) + 1
    for f in spec["files"]:
        for ff in src_p.glob(f):
            rn = str(ff)[pl:]
            tn = f"{dst_prefix}/{rn}"
            print(ff, "->", tn)
            tf.add(str(ff), tn, recursive=True)
    tf.close()
    print("Writing dist_path")
    shutil.move(tmp_path, dist_path)


if __name__ == "__main__":
    build(sys.argv[1])
