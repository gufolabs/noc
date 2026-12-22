# ---------------------------------------------------------------------
# MatchItem
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Any

# Third-party modules
from mongoengine.document import EmbeddedDocument
from mongoengine.fields import (
    EmbeddedDocumentListField,
    ListField,
    ObjectIdField,
    StringField,
)

# NOC modules
from noc.models.partials.matchcheck import MatchCheck
from noc.models.partials.matchdata import MatchData


class MatchItem(EmbeddedDocument):
    meta = {"strict": False, "auto_create_index": False}

    match_labels = ListField(StringField())
    match_groups = ListField(ObjectIdField())
    match_checks = EmbeddedDocumentListField(MatchCheck)
    match_data = EmbeddedDocumentListField(MatchData)
    # Action
    action = StringField(choices=["approve", "skip", "ignore"])

    def __str__(self):
        r = ""
        if self.match_labels:
            r += ",".join(self.match_labels)
        if self.match_checks:
            r += "AND" + ",".join(str(m) for m in self.match_checks)
        if self.match_data:
            r += "AND" + ",".join(str(m) for m in self.match_data)
        return r

    def is_match(
        self,
        labels: list[str],
        data: dict[str, Any],
        checks: dict[tuple[str, int], Any],
        groups: list[str],
    ) -> bool:
        if self.match_labels and set(self.match_labels) - set(labels):
            return False
        if self.match_groups and set(self.match_groups) - set(groups):
            return False
        if self.match_data and not data:
            return False
        if self.match_data and data:
            return all(d.is_match(data) for d in self.match_data)
        if self.match_checks and not checks:
            return False
        if self.match_checks and checks:
            return all(c.is_match(checks) for c in self.match_checks)
        return True

    @property
    def json_data(self) -> dict[str, Any]:
        r = {}
        if self.match_labels:
            r["match_labels"] = self.match_labels
        if self.match_checks:
            r["match_checks"] = [c.json_data for c in self.match_checks]
        if self.match_data:
            r["match_data"] = [c.json_data for c in self.match_data]
        return r
