# ----------------------------------------------------------------------
# IfDescPatternRule
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from mongoengine.document import EmbeddedDocument
from mongoengine.fields import BooleanField, StringField


class IfDescPatternRule(EmbeddedDocument):
    is_active = BooleanField(default=True)
    pattern = StringField()

    def __str__(self):
        return self.pattern
