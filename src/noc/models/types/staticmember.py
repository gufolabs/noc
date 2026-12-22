# ---------------------------------------------------------------------
# StaticMember
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Third-party modules
from pydantic import BaseModel

# NOC modules
from noc.core.mx import (
    NOTIFICATION_METHODS,
    NotificationContact,
)


class StaticMember(BaseModel):
    """
    Contact Members for notification Set
    """

    notification_method: str
    contact: str
    language: str | None = None
    time_pattern: int | None = None

    def get_contacts(self) -> list[NotificationContact]:
        """Build Notification Contact"""
        # NOC modules
        from noc.models.messageroute import MessageRoute

        r = []
        method, route = self.notification_method, None
        if method not in NOTIFICATION_METHODS:
            # Try Forward
            route = MessageRoute.get_by_id(method)
            if route:
                method, route = "webhook", str(route.id)
        r.extend(
            NotificationContact(
                contact=c,
                method=method,
                time_pattern=self.time_pattern,
                route=route,
            )
            for c in self.contact.split(",")
        )
        return r
