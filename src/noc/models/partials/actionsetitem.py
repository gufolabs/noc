# ----------------------------------------------------------------------
# ActionSetItem
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Future imports
from __future__ import annotations

# Python modules
from collections.abc import Iterable
from typing import TYPE_CHECKING, Any

# Third-party modules
from mongoengine.document import EmbeddedDocument
from mongoengine.fields import (
    BooleanField,
    ListField,
    StringField,
)

# NOC modules
from noc.core.mongo.fields import PlainReferenceField
from noc.models.types.cfgactioncommands import ScopeConfig

if TYPE_CHECKING:
    # NOC modules
    from noc.models.action import Action


class ActionSetItem(EmbeddedDocument):
    meta = {"strict": False, "auto_create_index": False}

    action: Action = PlainReferenceField("sa.Action", required=True)
    execute: str = StringField(
        # Success/Failed ?, from param
        choices=[
            ("D", "Disable"),
            ("E", "Enable"),
            ("R", "Rollback"),
            ("S", "Set"),
        ],
        default="S",
    )
    cancel: bool = BooleanField(default=False)
    params_ctx: list[str] = ListField(StringField())
    # domain: str = StringField()
    domain_scopes: list[str] = ListField(StringField())

    def is_match(self, scopes: list[ScopeConfig]) -> bool:
        if scopes and not self.domain_scopes:
            return False
        if scopes:
            return bool(set(self.domain_scopes).intersection({s.name for s in scopes}))
        return True

    def get_ctx(self, scopes: Iterable[ScopeConfig] | None = None, **kwargs) -> dict[str, Any]:
        """Processed Context"""
        r = {}
        r |= kwargs
        if not self.params_ctx:
            return r
        # Input
        for c in self.params_ctx:
            param, *set_params = c.split("::")
            if set_params and param in kwargs:
                r[set_params[0]] = kwargs[param]
        for sc in scopes:
            r[sc.name] = sc.value
        # Output
        return r

    @property
    def json_data(self) -> dict[str, Any]:
        r = {
            "action__name": self.action.name,
            "execute": self.execute,
            "cancel": self.cancel,
        }
        if self.domain_scopes:
            r["domain_scopes"] = list(self.domain_scopes)
        if self.params_ctx:
            r["params_ctx"] = list(self.params_ctx)
        return r
