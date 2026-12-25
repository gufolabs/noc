# ---------------------------------------------------------------------
# PrefixListCachePrefix
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Third-party modules
from mongoengine.document import EmbeddedDocument
from mongoengine.fields import IntField, StringField


class PrefixListCachePrefix(EmbeddedDocument):
    meta = {"strict": False, "auto_create_index": False}

    prefix = StringField(required=True)
    min = IntField(required=True)
    max = IntField(required=True)

    def __str__(self) -> str:
        return self.prefix
