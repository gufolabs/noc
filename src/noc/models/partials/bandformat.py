# ---------------------------------------------------------------------
# BandFormat
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Any

# Third-party modules
from mongoengine.document import EmbeddedDocument
from mongoengine.fields import (
    BooleanField,
    DictField,
    ListField,
    StringField,
)

# NOC modules
from noc.core.reporter.types import (
    ROOT_BAND,
)


class BandFormat(EmbeddedDocument):
    meta = {"strict": False, "auto_create_index": False}
    name = StringField(required=True)
    title_template = StringField()
    # Do not in table print
    is_header = BooleanField(default=False)
    column_format = ListField(DictField())

    @property
    def is_root(self) -> bool:
        return self.name == ROOT_BAND

    def __str__(self) -> str:
        return self.name

    @property
    def json_data(self) -> dict[str, Any]:
        r = {
            "name": self.name,
            "title_template": self.title_template,
        }
        if self.column_format:
            r["column_format"] = list(self.column_format)
        if self.is_header:
            r["is_header"] = self.is_header
        return r
