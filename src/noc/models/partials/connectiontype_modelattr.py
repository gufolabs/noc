# ---------------------------------------------------------------------
# ModelAttr
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Any

# Third-party modules
from mongoengine.document import EmbeddedDocument
from mongoengine.fields import (
    DynamicField,
    StringField,
)


class ModelAttr(EmbeddedDocument):
    meta = {"strict": False, "auto_create_index": False}
    interface = StringField()
    attr = StringField()
    value = DynamicField()

    def __str__(self) -> str:
        return f"{self.interface}.{self.attr} = {self.value}"

    @property
    def json_data(self) -> dict[str, Any]:
        return {
            "interface": self.interface,
            "attr": self.attr,
            "value": self.value,
        }
