# ---------------------------------------------------------------------
# AlarmPlugin
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Any

# Third-party modules
from mongoengine import fields
from mongoengine.document import EmbeddedDocument


class AlarmPlugin(EmbeddedDocument):
    meta = {"strict": False, "auto_create_index": False}

    name = fields.StringField()
    config = fields.DictField(default={})

    def __str__(self) -> str:
        return str(self.name)

    @property
    def json_data(self) -> dict[str, Any]:
        r = {
            "name": self.name,
        }
        if self.config:
            for key in self.config:
                r[key] = self.config[key]
        return r
