# ----------------------------------------------------------------------
# GZip compressor
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
import gzip
import io

from .base import BaseCompressor


class GZipCompressor(BaseCompressor):
    name = "gzip"
    ext = ".gz"

    def open(self) -> io.TextIOBase:
        return io.TextIOWrapper(gzip.GzipFile(self.path, self.mode))

    def close(self) -> None:
        assert self.f is not None
        self.f.close()
