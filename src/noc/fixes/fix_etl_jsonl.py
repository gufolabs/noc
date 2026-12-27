# ----------------------------------------------------------------------
# Fix ETL format to JSONL
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
import csv
from pathlib import Path

# NOC modules
from noc.config import config
from noc.core.compressor.base import compressor_loader
from noc.core.etl.models.base import etl_model_loader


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


def iter_cleaned(g):
    """
    Clean rows from unreadable characters
    Args:
        g: Iterator yielding lines
    """
    for line in g:
        yield line.replace("\x00", "")


def ensure_format(path) -> None:
    path = str(Path(path))
    comp = compressor_loader.get(config.etl.compression)
    if comp is None:
        return  # Compression format not found
    if comp.ext:
        if not path.endswith(comp.ext):
            return
        s_path = path[: -len(comp.ext)]
    else:
        s_path = path
    if not s_path.endswith(".csv"):
        return  # Already completed
    parts = Path(path).parent.parts
    if parts[-1] == "archive":
        name = parts[-2]
    else:
        name = parts[-1]
    model = etl_model_loader.get(name)
    if model is None:
        return  # Model not found
    new_path = comp.get_path(f"{s_path[:-4]}.jsonl")
    with comp(path).open() as f:
        reader = csv.reader(iter_cleaned(f))
        next(reader)  # Skip headers
        with comp(new_path, "w").open() as ff:
            for n, row in enumerate(reader):
                data = model.from_iter(row)
                if n:
                    ff.write(f"\n{data.json(exclude_defaults=True, exclude_unset=True)}")
                else:
                    ff.write(data.json(exclude_defaults=True, exclude_unset=True))
    Path(path).unlink()
