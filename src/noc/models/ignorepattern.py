# ---------------------------------------------------------------------
# IgnorePattern model
# Propagated to collectors
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Future imports
from __future__ import annotations

# Python modules
from collections.abc import Iterator
from typing import Any

# Third-party modules
from mongoengine.document import Document
from mongoengine.fields import BooleanField, EnumField, StringField

# NOC modules
from noc.config import config
from noc.core.change.decorator import change
from noc.core.fm.enum import EventSource
from noc.core.model.mixins.by_id.document import DocumentByIdMixin
from noc.core.model.mixins.model_id.base import ModelIdMixin

DATASTREAM_RULE_PREFIX = "ignore_pattern"


@change
class IgnorePattern(ModelIdMixin, DocumentByIdMixin, Document):
    meta = {
        "collection": "ignorepatterns",
        "strict": False,
        "auto_create_index": False,
        "indexes": [{"fields": ("source", "pattern"), "unique": True}],
    }
    _model_id = "fm.IgnorePattern"

    source: EventSource = EnumField(EventSource, default=EventSource.SYSLOG)
    pattern: str = StringField(required=True)
    is_active = BooleanField(default=True)
    description = StringField(required=False)

    def __str__(self) -> str:
        return f"{self.source}: {self.pattern}"

    def iter_changed_datastream(self, changed_fields=None) -> Iterator[tuple[str, str]]:
        if config.datastream.enable_cfgeventrules:
            yield "cfgeventrules", f"ignore_pattern:{self.id}"

    @classmethod
    def get_rule_config(cls, pattern: IgnorePattern) -> dict[str, Any]:
        """Return MetricConfig for Metrics service"""
        if not pattern.is_active:
            msg = "Rule not activated"
            raise KeyError(msg)
        return {
            "id": f"{DATASTREAM_RULE_PREFIX}:{pattern.id}",
            "$type": DATASTREAM_RULE_PREFIX,
            "name": str(pattern),
            "message_rx": pattern.pattern,
            "sources": [pattern.source.value],
        }
