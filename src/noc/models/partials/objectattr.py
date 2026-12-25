# ---------------------------------------------------------------------
# ObjectAttr
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Third-party modules
from mongoengine.document import EmbeddedDocument
from mongoengine.fields import (
    DynamicField,
    StringField,
)


class ObjectAttr(EmbeddedDocument):
    interface = StringField()
    attr = StringField()
    value = DynamicField()
    scope = StringField()

    def __str__(self) -> str:
        if self.scope:
            return f"{self.interface}.{self.attr}@{self.scope} = {self.value}"
        return f"{self.interface}.{self.attr} = {self.value}"
