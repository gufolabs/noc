# ----------------------------------------------------------------------
# Fix ETL file/compression format
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
from pathlib import Path

# NOC modules
from noc.config import config
from noc.core.compressor.base import compressor_loader

ext_map = {
    cc.ext: cc
    for cc in (compressor_loader.get(c) for c in compressor_loader.keys())
    if cc and cc.ext is not None
}


def fix() -> None:
    root = Path(config.path.etl_import)
    if not root.exists():
        return  # Nothing to convert
    for rs_root in root.iterdir():
        for sys_root in rs_root.iterdir():
            if not sys_root.exists():
                continue
            imports = [f for f in sys_root.iterdir() if f.name.startswith("import.csv")]
            if any(f.name == "import.csv" for f in imports):
                ensure_format(sys_root / "import.csv")
            elif len(imports) == 1:
                ensure_format(imports[0])
            arch_root = sys_root / "archive"
            if not arch_root.exists():
                continue
            archives = {f for f in arch_root.iterdir() if f.name.startswith("import-")}
            for f in archives:
                ensure_format(f)


def ensure_format(path: str | Path) -> None:
    path = str(Path(path))
    dst_comp = compressor_loader.get(config.etl.compression)
    if dst_comp is None:
        print(f"[{path}] Compression format not found. Skipping")
        return  # Format not found
    if path.endswith(dst_comp.ext) and (path.endswith(".csv") and not dst_comp.ext):
        print(f"[{path}] Already compressed")
        return  # Already compressed
    src_ext = ""
    for ext in ext_map:
        if path.endswith(ext) or (path.endswith(".csv") and not ext):
            src_ext = ext
            break
    if src_ext == dst_comp.ext:
        print(f"[{path}] Already compressed. Skipping")
        return
    src_comp = ext_map[src_ext]
    dst_path = path[: -len(src_ext) if src_ext else None] + (dst_comp.ext or "")
    print(f"Repacking {path} -> {dst_path}")
    with src_comp(path, "r") as src, dst_comp(dst_path, "w") as dst:
        dst.write(src.read())
    Path(path).unlink()
