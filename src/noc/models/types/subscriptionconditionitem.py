# ---------------------------------------------------------------------
# SubscriptionConditionItem
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Third-party modules
from pydantic import BaseModel


class SubscriptionConditionItem(BaseModel):
    """
    Rules for Match message
        Attributes:
            labels: Match All labels in list
            resource_groups: Match Any resource group in List
            administrative_domain: Have Administrative domain in paths
    """

    labels: list[str] | None = None
    resource_groups: list[str] | None = None
    administrative_domain: int | None = None
