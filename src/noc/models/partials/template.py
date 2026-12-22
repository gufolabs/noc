# ---------------------------------------------------------------------
# Template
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
    FileField,
    StringField,
)


class Template(EmbeddedDocument):
    meta = {"strict": False, "auto_create_index": False}
    output_type = StringField()
    code = StringField(default="DEFAULT")
    content = FileField(required=False)
    output_name_pattern = StringField()
    is_alterable_output = BooleanField(default=True)
    has_preview = BooleanField(default=False)
    handler = StringField(default="simplereport", required=True)

    @property
    def json_data(self) -> dict[str, Any]:
        r = {
            "code": self.code,
            "output_type": self.output_type,
            "is_alterable_output": self.is_alterable_output,
            "has_preview": self.has_preview,
            "handler": self.handler,
        }
        if self.output_name_pattern:
            r["output_name_pattern"] = self.output_name_pattern
        return r
