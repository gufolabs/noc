# ----------------------------------------------------------------------
# PlatformMatch
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
from typing import Any

# Third-party modules
from mongoengine.document import EmbeddedDocument
from mongoengine.fields import (
    StringField,
)


class PlatformMatch(EmbeddedDocument):
    meta = {"strict": False, "auto_create_index": False}

    platform_re = StringField()
    version_re = StringField()

    def __str__(self) -> str:
        return f"{self.platform_re} - {self.version_re}"

    @property
    def json_data(self) -> dict[str, Any]:
        return {"platform_re": self.platform_re, "version_re": self.version_re}
