# ----------------------------------------------------------------------
# Plain compressor
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
import io
from pathlib import Path

from .base import BaseCompressor


class PlainCompressor(BaseCompressor):
    name = "plain"
    ext = ""

    def open(self) -> io.TextIOBase:
        return Path(self.path).open(self.mode)

    def close(self) -> None:
        assert self.f is not None
        self.f.close()
