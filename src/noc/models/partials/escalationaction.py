# ---------------------------------------------------------------------
# EscalationAction
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Third-party modules
from mongoengine.document import EmbeddedDocument
from mongoengine.fields import (
    BooleanField,
)

# NOC modules
from noc.core.fm.enum import AlarmAction
from noc.core.fm.request import AllowedAction
from noc.core.mongo.fields import ForeignKeyField
from noc.models.group import Group
from noc.models.user import User


class EscalationAction(EmbeddedDocument):
    meta = {"strict": False}
    user = ForeignKeyField(User)
    group = ForeignKeyField(Group)
    ack = BooleanField(default=False)
    close = BooleanField(default=False)
    log = BooleanField(default=False)
    subscribe = BooleanField(default=False)

    def get_config(self) -> list[AllowedAction]:
        """"""
        r = []
        if self.ack:
            r.append(AllowedAction(action=AlarmAction.ACK))
        if self.close:
            r.append(AllowedAction(action=AlarmAction.CLEAR))
        if self.subscribe:
            r.append(AllowedAction(action=AlarmAction.SUBSCRIBE))
        return r
