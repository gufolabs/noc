# ----------------------------------------------------------------------
# CalculatedStatusRule
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from mongoengine.document import EmbeddedDocument
from mongoengine.fields import (
    EnumField,
    IntField,
    ReferenceField,
    StringField,
)

# NOC modules
from noc.core.models.servicestatus import Status

from ..resourcegroup import ResourceGroup
from ..types.serviceprofile_consts import condition_map


class CalculatedStatusRule(EmbeddedDocument):
    """
    Calculate status rule
    1. Input - List[Tuple[Status, <weight>]]
    2. Filter input list by min/max status
    3. Filtered weights - calculate weights
    4. Compare calculate value with condition
    5. if match - return set_status
    6. Without match - return
    """

    meta = {"strict": False, "auto_create_index": False}

    group: ResourceGroup | None = ReferenceField(ResourceGroup, required=False)
    type = StringField(
        choices=[
            ("S", "Service (Using)"),
            ("C", "Client (Using)"),
            # ("G", "Service Group (Using)"),
            ("U", "Parent (UP)"),
            ("D", "Children (Down)"),
        ],
        default="S",
    )
    weight_function = StringField(
        choices=[  # ty: ignore[invalid-argument-type]
            ("C", "Count"),
            ("CP", "Percent"),
            ("MIN", "Minimal"),
            ("MAX", "Maximum"),
        ]
    )
    op = StringField(choices=["=", ">=", "<="], default="=")
    weight = IntField(min_value=0)
    # Value
    # Capabilities, check int Type
    min_status = EnumField(Status)
    max_status = EnumField(Status)
    # For instance ?
    set_status = EnumField(Status, required=True)

    def __str__(self) -> str:
        if self.weight:
            s = f" {self.op} {self.weight} -> {self.set_status.name}"
        else:
            s = f" {self.op} -> {self.set_status.name}"
        if self.min_status or self.max_status:
            return f"({self.min_status} <> {self.max_status}) {s}"
        return s

    def get_status(self, statuses: dict[Status, int]) -> Status | None:
        weights = tuple(w for s, w in statuses.items() if self.is_match_status(s))
        if not weights:
            return None
        if not self.weight:
            return self.set_status
        weight = self.calculate_weight(weights, max_weight=sum(w for s, w in statuses.items()))
        if condition_map[self.op](weight, self.weight):
            return self.set_status
        return None

    # calculate_status - statuses - List[(status, weight)]

    def is_match_status(self, status: Status) -> bool:
        if self.min_status and status < self.min_status:
            return False
        return not (self.max_status and status >= self.max_status)

    def is_match(self, status: Status, weight: int) -> bool:
        if not self.min_status and status < self.min_status:
            return False
        if self.max_status and status >= self.max_status:
            return False
        if self.weight:
            return condition_map[self.op](weight, self.weight)
        return True

    def calculate_weight(self, weights: tuple[int, ...], max_weight: int = 1) -> float:
        if self.weight_function == "C":
            return len(weights)
        if self.weight_function == "MIN":
            return min(weights)
        if self.weight_function == "MAX":
            return max(weights)
        if self.weight_function == "CP":
            # filter by min/max status
            return round(sum(weights) / max_weight * 100, 2)
        return round(sum(weights) / len(weights), 2)
