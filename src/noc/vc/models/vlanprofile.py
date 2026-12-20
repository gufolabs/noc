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
from typing import Self, cast

# Third-party modules
import cachetools
from bson import ObjectId
from mongoengine.document import Document
from mongoengine.fields import EnumField, ListField, StringField

# NOC modules
from noc.core.change.decorator import change
from noc.core.model.decorator import on_delete_check, on_save
from noc.core.model.mixins.bi.document import DocumentBiSyncMixin
from noc.core.mongo.fields import ForeignKeyField, PlainReferenceField
from noc.core.vlanroles import VLANRole
from noc.main.models.label import Label
from noc.main.models.remotesystem import RemoteSystem
from noc.main.models.style import Style
from noc.wf.models.workflow import Workflow

id_lock = Lock()


VLAN_ROLE_LABEL_SCOPE = "vlanrole"


@Label.model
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
class VLANProfile(DocumentBiSyncMixin, Document):
    meta = {
        "collection": "vlanprofiles",
        "strict": False,
        "auto_create_index": False,
        "indexes": ["labels"],
    }

    name = StringField(unique=True, required=True)
    description = StringField()
    # VLAN workflow
    workflow = PlainReferenceField(Workflow, required=True)
    style = ForeignKeyField(Style)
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
    # Integration with external NRI and TT systems
    # Reference to remote system object has been imported from
    remote_system = PlainReferenceField(RemoteSystem)
    # Object id in remote system
    remote_id = StringField()

    _id_cache = cachetools.TTLCache(maxsize=100, ttl=60)
    _default_cache = cachetools.TTLCache(maxsize=10, ttl=60)

    DEFAULT_PROFILE_NAME = "default"
    DEFAULT_WORKFLOW_NAME = "Default Resource"

    def __str__(self):
        return self.name

    @classmethod
    @cachetools.cached(_id_cache, lock=id_lock)
    def get_by_id(cls, oid: str | ObjectId) -> VLANProfile | None:
        return VLANProfile.objects.filter(id=oid).first()

    @classmethod
    def can_set_label(cls, label):
        return Label.get_effective_setting(label, "enable_vlan")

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
    def role_label(self):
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
