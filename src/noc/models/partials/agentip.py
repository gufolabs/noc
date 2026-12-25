# ----------------------------------------------------------------------
# AgentIp
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from mongoengine import EmbeddedDocument
from mongoengine.fields import (
    StringField,
)


class AgentIp(EmbeddedDocument):
    ip = StringField()

    def __str__(self) -> str:
        return str(self.ip)
