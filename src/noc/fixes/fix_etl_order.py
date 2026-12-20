# ---------------------------------------------------------------------
# Fix ETL extraction sorting order
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import csv
import gzip
import shutil
from pathlib import Path

# NOC modules
from noc.config import config

PATTERNS = [
    "*/*/import.csv.gz",
    "*/*/archive/*.csv.gz",
]


def fix() -> None:
    root = Path(config.path.etl_import)
    for pattern in PATTERNS:
        for path in root.glob(pattern):
            print(f"Fixing order in {path}:")
            tmp_path = path.with_name(path.name + "~")
            with gzip.open(path, "r") as f_in:
                reader = csv.reader(f_in)
                data = sorted(row for row in reader)
            with gzip.open(tmp_path, "w") as f_out:
                writer = csv.writer(f_out)
                writer.writerows(data)
            path.unlink()
            shutil.move(tmp_path, path)
            print("    ... done")
