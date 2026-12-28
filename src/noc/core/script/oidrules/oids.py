# ----------------------------------------------------------------------
# OIDsRule
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

from .oid import OIDRule


class OIDsRule:
    """Multiple items for single metric"""

    name = "oids"

    def __init__(self, oids) -> None:
        self.oids = oids

    def iter_oids(self, script, metric):
        for rule in self.oids:
            yield from rule.iter_oids(script, metric)

    @classmethod
    def from_json(cls, data) -> OIDsRule:
        if "oids" not in data:
            msg = "oids is required"
            raise ValueError(msg)
        if not isinstance(data["oids"], list):
            msg = "oids must be list"
            raise ValueError(msg)
        return OIDsRule(oids=[OIDRule.from_json(d) for d in data["oids"]])
