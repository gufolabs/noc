# ---------------------------------------------------------------------
# SubscriptionSettingItem
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Third-party modules
from pydantic import BaseModel, model_validator


class SubscriptionSettingItem(BaseModel):
    """
    Attributes:
        group: User group for apply settings
        allow_subscribe: Allow subscribe to group
        auto_subscription: Create subscription record
        notify_if_subscribed: Send notification if Subscription Changed
    """

    user: int | None = None
    group: int | None = None
    allow_subscribe: bool = False
    auto_subscription: bool = False
    notify_if_subscribed: bool = False

    @model_validator(mode="after")
    def check_user_group_match(self):
        if not self.user and not self.group:
            msg = "User or Group must be set"
            raise ValueError(msg)
        return self
