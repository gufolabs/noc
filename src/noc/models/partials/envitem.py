# ----------------------------------------------------------------------
# EnvItem
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from mongoengine.document import EmbeddedDocument
from mongoengine.fields import (
    StringField,
)


class EnvItem(EmbeddedDocument):
    """
    Environment item
    """

    key = StringField()
    value = StringField()

    def __str__(self) -> str:
        return str(self.key)
