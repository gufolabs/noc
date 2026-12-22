# ---------------------------------------------------------------------
# SummaryItem
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Third-party modules
from mongoengine.document import EmbeddedDocument
from mongoengine.fields import IntField, ObjectIdField


class SummaryItem(EmbeddedDocument):
    profile = ObjectIdField()
    summary = IntField()

    @classmethod
    def items_to_dict(cls, items):
        """
        Convert a list of summary items to dict profile -> summary
        """
        return {r.profile: r.summary for r in items}

    @classmethod
    def dict_to_items(cls, d):
        """
        Convert a dict of profile -> summary to list of SummaryItem
        """
        return [SummaryItem(profile=k, summary=d[k]) for k in sorted(d)]
