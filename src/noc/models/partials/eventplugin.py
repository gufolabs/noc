# ---------------------------------------------------------------------
# EventPlugin
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Third-party modules
from mongoengine.document import EmbeddedDocument
from mongoengine.fields import (
    DictField,
    StringField,
)


class EventPlugin(EmbeddedDocument):
    meta = {"strict": False}

    name = StringField()
    config = DictField(default={})

    def __str__(self) -> str:
        return str(self.name)
