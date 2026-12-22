# ---------------------------------------------------------------------
# Match
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Any

# Third-party modules
from mongoengine.document import EmbeddedDocument
from mongoengine.fields import (
    ListField,
    ReferenceField,
    StringField,
)
from mongoengine.queryset.visitor import Q as m_q

# NOC modules
from noc.models.remotesystem import RemoteSystem
from noc.models.resourcegroup import ResourceGroup
from noc.models.state import State


class Match(EmbeddedDocument):
    meta = {"strict": False, "auto_create_index": False}

    labels = ListField(StringField())
    exclude_labels = ListField(StringField())
    groups: list[ResourceGroup] = ListField(ReferenceField(ResourceGroup, required=True))
    ex_groups: list[ResourceGroup] = ListField(ReferenceField(ResourceGroup, required=True))
    remote_system: RemoteSystem | None = ReferenceField(RemoteSystem, required=False)
    wf_states: list[State] = ListField(ReferenceField(State, required=True))

    def clean(self) -> None:
        super().clean()
        if not self.groups and not self.labels and not self.remote_system and not self.wf_states:
            msg = "One of condition must be set"
            raise ValueError(msg)

    def get_q(self):
        """Return instance queryset"""
        q = m_q()
        if self.labels:
            q &= m_q(effective_labels_all=self.labels)
        if self.groups:
            q &= m_q(effective_service_groups__all=self.groups)
        return q

    def get_match_expr(self) -> dict[str, Any]:
        r = {}
        if self.labels:
            r["labels"] = {"$all": list(self.labels)}
        if self.groups:
            r["service_groups"] = {"$all": list(self.groups)}
        if self.wf_states:
            r["state"] = {"$in": [str(x.id) for x in self.wf_states]}
        if self.remote_system:
            r["remote_system"] = str(self.remote_system.name)
        return r
