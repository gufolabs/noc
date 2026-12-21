# ----------------------------------------------------------------------
# VPN
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Future imports
from __future__ import annotations

# Third-party modules
from mongoengine.document import Document, EmbeddedDocument
from mongoengine.errors import ValidationError
from mongoengine.fields import EmbeddedDocumentListField, ListField, StringField

# NOC modules
from noc.core.model.decorator import on_delete_check
from noc.core.model.mixins.bi.document import DocumentBiSyncMixin
from noc.core.model.mixins.by_id.document import DocumentByIdMixin
from noc.core.model.mixins.model_id.base import ModelIdMixin
from noc.core.mongo.fields import ForeignKeyField, PlainReferenceField
from noc.core.wf.decorator import workflow
from noc.main.models.label import Label
from noc.main.models.remotesystem import RemoteSystem
from noc.models_spike.project import Project
from noc.sa.models.managedobject import ManagedObject
from noc.wf.models.state import State

from .vpnprofile import VPNProfile


class RouteTargetItem(EmbeddedDocument):
    """
    Global (managed_object is None) or object-local VRF topology settings
    """

    rd = StringField()
    managed_object = ForeignKeyField(ManagedObject)
    # forwarding_instance
    op = StringField(choices=[("both", "both"), ("import", "import"), ("export", "export")])
    target = StringField()


@Label.model
@on_delete_check(check=[("vc.VPN", "parent")])
@workflow
class VPN(ModelIdMixin, DocumentByIdMixin, DocumentBiSyncMixin, Document):
    meta = {
        "collection": "vpns",
        "strict": False,
        "auto_create_index": False,
        "indexes": ["labels", "effective_labels"],
    }
    _model_id = "vc.VPN"

    name = StringField(unique=True, required=True)
    profile = PlainReferenceField(VPNProfile)
    description = StringField()
    state = PlainReferenceField(State)
    # Link to parent overlay
    parent = PlainReferenceField("self")
    project = ForeignKeyField(Project)
    route_target = EmbeddedDocumentListField(RouteTargetItem)
    # Labels
    labels = ListField(StringField())
    effective_labels = ListField(StringField())
    # Integration with external NRI and TT systems
    # Reference to remote system object has been imported from
    remote_system = PlainReferenceField(RemoteSystem)
    # Object id in remote system
    remote_id = StringField()
    # @todo: last_seen
    # @todo: expired

    def __str__(self):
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

    @classmethod
    def can_set_label(cls, label):
        return Label.get_effective_setting(label, "enable_vpn")

    def get_css_class(self) -> str | None:
        return self.profile.get_css_class() if self.profile else None
