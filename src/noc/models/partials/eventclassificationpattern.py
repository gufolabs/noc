# ---------------------------------------------------------------------
# EventClassificationPattern
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Third-party modules
from mongoengine.document import EmbeddedDocument
from mongoengine.fields import (
    StringField,
)


class EventClassificationPattern(EmbeddedDocument):
    meta = {"strict": False}
    key_re = StringField(required=True)
    value_re = StringField(required=True)

    def __str__(self) -> str:
        return f"'{self.key_re}' : '{self.value_re}'"

    def __eq__(self, other):
        return self.key_re == other.key_re and self.value_re == other.value_re

    @property
    def json_data(self) -> dict[str, str]:
        return {
            "key_re": self.key_re,
            "value_re": self.value_re,
        }
