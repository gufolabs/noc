# ----------------------------------------------------------------------
# APIAccessACL
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from mongoengine.document import EmbeddedDocument
from mongoengine.fields import BooleanField, StringField


class APIAccessACL(EmbeddedDocument):
    prefix = StringField()
    is_active = BooleanField(default=True)
    description = StringField()

    def __str__(self) -> str:
        if self.is_active:
            return str(self.prefix)
        return f"{self.prefix} (inactive)"
