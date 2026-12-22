# ---------------------------------------------------------------------
# AffectedRule
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Future imports
from __future__ import annotations

# Python modules
from typing import TYPE_CHECKING

# Third-party modules
from mongoengine.document import EmbeddedDocument
from mongoengine.fields import (
    BooleanField,
    StringField,
)

# NOC modules
from noc.core.mongo.fields import PlainReferenceField

if TYPE_CHECKING:
    # NOC modules
    from noc.models.reactionrule import ReactionRule


class AffectedRule(EmbeddedDocument):
    meta = {"strict": False, "auto_create_index": False}

    model_id: str = StringField(required=False)
    op: str = StringField(default="topology")
    rule: ReactionRule | None = PlainReferenceField("sa.ReactionRule", required=False)
    # RollBack Rule
    # Affected DataStream
    # datastream = StringField(required=False)
    # Add Result to Ctx
    extend_ctx: bool = BooleanField(default=False)
    suppress_action: bool = BooleanField(default=False)
