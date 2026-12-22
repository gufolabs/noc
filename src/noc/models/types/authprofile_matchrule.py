# ----------------------------------------------------------------------
# MatchRule
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from pydantic import BaseModel, field_validator

# NOC modules
from noc.models.handler import Handler


class MatchRule(BaseModel):
    dynamic_order: int = 0
    labels: list[str] = []
    handler: str | None

    @field_validator("handler")
    def handler_must_handler(cls, v):  # pylint: disable=no-self-argument
        if not v:
            return v
        h = Handler.objects.filter(id=v).first()
        if not h:
            msg = f"[{h}] Handler not found"
            raise ValueError(msg)
        if not h.allow_match_rule:
            msg = f"[{h}] Handler must be set Allow Match Rule"
            raise ValueError(msg)
        return str(h.id)
