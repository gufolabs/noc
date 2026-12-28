# ----------------------------------------------------------------------
# VLAN Profile
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Future imports
from __future__ import annotations

# Python modules
from threading import Lock
from typing import ClassVar, Self, cast

# Third-party modules
import cachetools
from mongoengine.document import Document
from mongoengine.fields import EnumField, ListField, StringField

# NOC modules
from noc.core.change.decorator import change
from noc.core.model.decorator import on_delete_check, on_save
from noc.core.model.mixins.bi.document import DocumentBiSyncMixin
from noc.core.model.mixins.by_id.document import DocumentByIdMixin
from noc.core.model.mixins.label import LabelMixin
from noc.core.model.mixins.model_id.base import ModelIdMixin
from noc.core.mongo.fields import ForeignKeyField, PlainReferenceField
from noc.core.vlanroles import VLANRole

from .label import Label
from .remotesystem import RemoteSystem
from .style import Style
from .workflow import Workflow

id_lock = Lock()

VLAN_ROLE_LABEL_SCOPE = "vlanrole"


@on_save
@change
@on_delete_check(
    check=[
        ("vc.VLAN", "profile"),
        ("vc.L2Domain", "default_vlan_profile"),
        ("vc.L2DomainProfile", "default_vlan_profile"),
        ("inv.NetworkSegmentProfile", "default_vlan_profile"),
    ]
)
class VLANProfile(ModelIdMixin, DocumentByIdMixin, DocumentBiSyncMixin, Document, LabelMixin):
    meta = {
        "collection": "vlanprofiles",
        "strict": False,
        "auto_create_index": False,
        "indexes": ["labels"],
    }
    _model_id = "vc.VLANProfile"
    enable_setting: ClassVar[str | None] = "enable_vlan"

    name = StringField(unique=True, required=True)
    description = StringField()
    # VLAN workflow
    workflow: Workflow = PlainReferenceField(Workflow, required=True)
    style: Style | None = ForeignKeyField(Style)
    role: VLANRole | None = EnumField(VLANRole, required=False)
    provisioning_policy: str = StringField(
        choices=[
            ("P", "Domain"),
            ("D", "Disable"),
            ("E", "Enable"),
            ("M", "Manual"),
            ("A", "Add Only"),
        ],
        default="P",
    )
    # Labels
    labels = ListField(StringField())
    effective_labels = ListField(StringField())
    # Integration with external NRI and TT systems
    # Reference to remote system object has been imported from
    remote_system: RemoteSystem | None = PlainReferenceField(RemoteSystem)
    # Object id in remote system
    remote_id = StringField()

    _default_cache = cachetools.TTLCache(maxsize=10, ttl=60)

    DEFAULT_PROFILE_NAME = "default"
    DEFAULT_WORKFLOW_NAME = "Default Resource"

    def __str__(self) -> str:
        return self.name

    @classmethod
    @cachetools.cached(_default_cache, lock=id_lock)
    def get_default_profile(cls) -> Self:
        vp = VLANProfile.objects.filter(name=cls.DEFAULT_PROFILE_NAME).first()
        if not vp:
            vp = cls(
                name=cls.DEFAULT_PROFILE_NAME,
                description="Default VLAN Profile",
                workflow=Workflow.objects.filter(name=cls.DEFAULT_WORKFLOW_NAME).first(),
            )
            vp.save()
        return cast("Self", vp)

    @property
    def role_label(self) -> str | None:
        """Generate role label"""
        if not self.role:
            return None
        if self.role == VLANRole.PROFILE:
            return f"{VLAN_ROLE_LABEL_SCOPE}::{self.name}"
        return f"{VLAN_ROLE_LABEL_SCOPE}::{self.role.value}"

    def on_save(self) -> None:
        if self.role_label:
            Label.ensure_label(self.role_label, model_ids=["vc.VLAN", "inv.Interface"])

    def get_css_class(self) -> str | None:
        return self.style.get_css_class() if self.style else None
