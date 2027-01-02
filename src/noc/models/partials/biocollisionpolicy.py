# ---------------------------------------------------------------------
# BioCollisionPolicy
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Third-party modules
from mongoengine.document import EmbeddedDocument
from mongoengine.fields import (
    IntField,
    StringField,
)

# NOC modules
from noc.core.mongo.fields import PlainReferenceField


class BioCollisionPolicy(EmbeddedDocument):
    # Minmal attacker level for apply rule
    min_attacker_level = IntField(min_value=0, max_value=100, default=0)
    # Max attacker level for apply rule
    max_attacker_level = IntField(min_value=0, max_value=100, default=0)
    # Type of segment to match: persistent, floating, all
    match_type = StringField(choices=[("p", "Persistent"), ("f", "Float"), ("*", "All")])  # ty: ignore[invalid-argument-type]
    # Neighbor level comparison (only with require_link)
    match_level = StringField(
        choices=[(x, x) for x in ("-", "<", "<=", "==", ">=", ">", "*")], default="-"
    )
    power_function = StringField(
        choices=[
            ("AVG", "Average level"),
            ("SUM", "Summary level"),
            ("MAX", "Max level"),
            ("MIN", "Minimal"),
            ("DIFF", "Diff level"),
        ],
        default="SUM",
    )
    # Proposed policy
    policy = StringField(
        choices=[
            ("merge", "Merge"),
            ("keep", "Keep"),
            ("eat", "Eat"),
            ("feed", "Feed"),
            ("calcify", "Calcify"),
        ],
        default="keep",
    )
    # Target segment profile on calcification
    calcified_profile = PlainReferenceField("inv.NetworkSegmentProfile")

    def __str__(self) -> str:
        return f"{self.match_type} {self.match_level} -> {self.policy}"

    def check(
        self,
        persistent: bool,
        attacker_level: int | None = None,
        target_level: int | None = None,
    ):
        if (
            attacker_level is not None
            and target_level is not None
            and (
                (self.min_attacker_level and attacker_level < self.min_attacker_level)
                or (self.max_attacker_level and attacker_level > self.max_attacker_level)
            )
        ):
            # Rule is not applicable
            return None
        return self.check_type(persistent) and self.check_level(attacker_level, target_level)

    def check_type(self, persistent: bool) -> bool:
        """
        Check for matching by type
        """
        if self.match_type == "p" and not persistent:
            return False
        return not (self.match_type == "f" and persistent)

    def check_level(
        self, attacker_level: int | None = None, target_level: int | None = None
    ) -> bool:
        if self.match_level == "-":
            return attacker_level is None and target_level is None
        if attacker_level is None or target_level is None:
            return False
        if self.match_level == "*":
            return True
        if self.match_level == "<" and attacker_level < target_level:
            return True
        if self.match_level == "<=" and attacker_level <= target_level:
            return True
        if self.match_level == "==" and attacker_level == target_level:
            return True
        if self.match_level == ">=" and attacker_level >= target_level:
            return True
        return bool(self.match_level == ">" and attacker_level > target_level)
