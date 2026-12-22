# ---------------------------------------------------------------------
# MessageTypeItem
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Third-party modules
from pydantic import BaseModel

# NOC modules
from noc.core.mx import (
    MessageType,
)


class MessageTypeItem(BaseModel):
    message_type: MessageType
    template: int | None = None
    language: str | None = None
    deny: bool = False
