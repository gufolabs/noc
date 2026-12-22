# ---------------------------------------------------------------------
# EventClassificationTestCase
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Third-party modules
from mongoengine.document import EmbeddedDocument
from mongoengine.fields import (
    DictField,
    ListField,
    StringField,
)


class EventClassificationTestCase(EmbeddedDocument):
    meta = {"strict": False}
    message = StringField()
    raw_vars = ListField(DictField())
    input_labels = ListField(StringField())

    @property
    def json_data(self):
        r = {
            "message": self.message,
            "raw_vars": self.raw_vars,
        }
        if self.input_labels:
            r["input_labels"] = list(self.input_labels)
        return r
