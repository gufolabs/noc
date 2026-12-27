# ----------------------------------------------------------------------
# Base BI extractor
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
import datetime as dt
import gzip
import itertools
from pathlib import Path

# Third-party modules
import orjson

# NOC modules
from noc.config import config
from noc.core.fileutils import make_persistent


class Stream:
    CHUNK_SIZE = config.bi.chunk_size

    def __init__(self, model, prefix, date=None) -> None:
        self.prefix = prefix
        self.model = model
        self.date = date or dt.date.today()
        self.chunk_count = itertools.count()
        self.out = None
        self.out_path = None
        now = dt.datetime.now()
        self.fs = f"{self.model._meta.db_table}-{now.strftime('%Y-%m-%d-%H-%M-%S-%f')}"
        self.chunk_size = 0
        self.ts_field = self.model._meta.ordered_fields[1].name

    def __del__(self) -> None:
        if self.out:
            assert self.out_path is not None
            self.out_path.unlink()

    def push(self, date=None, **kwargs) -> None:
        if not date:
            if self.ts_field:
                ts = kwargs[self.ts_field]
                date = dt.date(year=ts.year, month=ts.month, day=ts.day)
        if not self.out:
            self.out_path = (
                Path(self.prefix) / f"{self.fs}-{int(next(self.chunk_count)):06}.jsonl.gz.tmp"
            )
            self.out = gzip.open(self.out_path, "wb")
            self.chunk_size = 0
        self.out.write(orjson.dumps(self.model.to_json(date=date, **kwargs)))
        self.out.write(b"\n")
        self.chunk_size += 1
        if self.chunk_size == self.CHUNK_SIZE:
            self.out.close()
            make_persistent(self.out_path)
            self.out = None

    def finish(self) -> None:
        if self.out:
            self.out.close()
            make_persistent(self.out_path)
            self.out = None
