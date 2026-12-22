# ----------------------------------------------------------------------
# MatchRule
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
from typing import Any

# Third-party modules
from django.db.models.query_utils import Q as d_Q
from pydantic import BaseModel, field_validator, model_validator

# NOC modules
from noc.models.resourcegroup import ResourceGroup


class MatchRule(BaseModel):
    dynamic_order: int = 0
    labels: list[str] = []
    resource_groups: list[str] = []

    @field_validator("resource_groups")
    def groups_must_groups(cls, v):  # pylint: disable=no-self-argument
        if not v:
            return []
        for g in v:
            rg = ResourceGroup.get_by_id(g)
            if not rg:
                msg = f"Unknown Group with id: {g}"
                raise ValueError(msg)
        return v

    @model_validator(mode="after")
    def check_any_conditions(self):
        if not self.labels and not self.resource_groups:
            msg = "One of condition must be set"
            raise ValueError(msg)
        return self

    def get_q(self):
        """Return instance queryset"""
        q = d_Q()
        if self.labels:
            q &= d_Q(effective_labels__contains=self.labels)
        if self.resource_groups:
            q &= d_Q(effective_service_groups__contains=self.resource_groups)
        return q

    def get_match_expr(self) -> dict[str, Any]:
        r = {}
        if self.labels:
            r["labels"] = {"$all": list(self.labels)}
        if self.resource_groups:
            r["service_groups"] = {"$all": list(self.resource_groups)}
        # if self.name_patter:
        #     r["name"] = {"$regex": self.name_patter}
        # if self.description_patter:
        #     r["description"] = {"$regex": self.description_patter}
        return r
