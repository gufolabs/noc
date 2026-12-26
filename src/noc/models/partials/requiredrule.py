# ----------------------------------------------------------------------
# RequiredRule
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
from typing import Any

# Third-party modules
from mongoengine.document import EmbeddedDocument
from mongoengine.fields import (
    ListField,
    StringField,
)


class RequiredRule(EmbeddedDocument):
    labels: list[str] = ListField(StringField())
    exclude_labels: list[str] = ListField(StringField())

    def __str__(self) -> str:
        return f"{', '.join(self.labels)}"

    def json_data(self) -> dict[str, Any]:
        return {
            "labels": list(self.labels),
            "exclude_labels": list(self.exclude_labels),
        }

    def is_match(self, labels: list[str]) -> bool:
        if self.exclude_labels and not set(self.exclude_labels) - set(labels):
            return False
        return bool(not set(self.labels) - set(labels))
