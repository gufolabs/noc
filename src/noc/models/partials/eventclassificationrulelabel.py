# ---------------------------------------------------------------------
# EventClassificationRuleLabel
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Third-party modules
from mongoengine.document import EmbeddedDocument
from mongoengine.fields import (
    BooleanField,
    StringField,
)


class EventClassificationRuleLabel(EmbeddedDocument):
    meta = {"strict": False}
    wildcard = StringField(required=True)
    is_required = BooleanField(default=True)
    # set_label = StringField(required=False)
    # rewrite_label
    set_var = StringField()

    def __str__(self) -> str:
        if self.is_required:
            return f"{self.wildcard} (required)"
        return self.wildcard

    @property
    def json_data(self):
        r = {"wildcard": self.wildcard, "is_required": self.is_required}
        if self.set_var:
            r["set_var"] = self.set_var
        return r
