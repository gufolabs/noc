# ----------------------------------------------------------------------
# VPN
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Future imports

# Python modules
from typing import ClassVar

# Third-party modules
from mongoengine.document import Document
from mongoengine.errors import ValidationError
from mongoengine.fields import EmbeddedDocumentListField, ListField, StringField

# NOC modules
from noc.core.model.decorator import on_delete_check
from noc.core.model.mixins.bi.document import DocumentBiSyncMixin
from noc.core.model.mixins.by_id.document import DocumentByIdMixin
from noc.core.model.mixins.label import LabelMixin
from noc.core.model.mixins.model_id.base import ModelIdMixin
from noc.core.mongo.fields import ForeignKeyField, PlainReferenceField
from noc.core.wf.decorator import workflow

from .partials.routetargetitem import RouteTargetItem  # noqa: F401
from .project import Project
from .remotesystem import RemoteSystem
from .state import State
from .vpnprofile import VPNProfile


@on_delete_check(check=[("vc.VPN", "parent")])
@workflow
class VPN(ModelIdMixin, DocumentByIdMixin, DocumentBiSyncMixin, Document, LabelMixin):
    meta = {
        "collection": "vpns",
        "strict": False,
        "auto_create_index": False,
        "indexes": ["labels", "effective_labels"],
    }
    _model_id = "vc.VPN"
    enable_setting: ClassVar[str | None] = "enable_vpn"

    name = StringField(unique=True, required=True)
    profile: VPNProfile = PlainReferenceField(VPNProfile, required=True)
    description = StringField()
    state: State | None = PlainReferenceField(State)
    # Link to parent overlay
    parent: VPN | None = PlainReferenceField("self")
    project: Project | None = ForeignKeyField(Project)
    route_target = EmbeddedDocumentListField(RouteTargetItem)
    # Labels
    labels = ListField(StringField())
    effective_labels = ListField(StringField())
    # Integration with external NRI and TT systems
    # Reference to remote system object has been imported from
    remote_system: RemoteSystem | None = PlainReferenceField(RemoteSystem)
    # Object id in remote system
    remote_id = StringField()
    # @todo: last_seen
    # @todo: expired

    def __str__(self) -> str:
        return self.name

    def clean(self) -> None:
        super().clean()
        if self.id and "parent" in self._changed_fields and self.has_loop:
            msg = "Creating VPN loop"
            raise ValidationError(msg)

    @property
    def has_loop(self) -> bool:
        """
        Check if object creates loop
        """
        if not self.id:
            return False
        p = self.parent
        while p:
            if p.id == self.id:
                return True
            p = p.parent
        return False

    def get_css_class(self) -> str | None:
        return self.profile.get_css_class() if self.profile else None
