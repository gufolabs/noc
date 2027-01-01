# ----------------------------------------------------------------------
# Plain compressor
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
import io
from pathlib import Path
from typing import cast

from .base import BaseCompressor


class PlainCompressor(BaseCompressor):
    name = "plain"
    ext = ""

    def open(self) -> io.TextIOBase:
        return cast("io.TextIOBase", Path(self.path).open(self.mode))

    def close(self) -> None:
        assert self.f is not None
        self.f.close()
