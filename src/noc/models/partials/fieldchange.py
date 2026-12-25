# ---------------------------------------------------------------------
# FieldChange
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Third-party modules
from mongoengine.document import EmbeddedDocument
from mongoengine.fields import StringField


class FieldChange(EmbeddedDocument):
    meta = {"strict": False, "auto_create_index": False}
    field = StringField()
    old = StringField(required=False)
    new = StringField(required=False)

    def __str__(self) -> str:
        return str(self.field)
