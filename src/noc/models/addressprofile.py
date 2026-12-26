# ----------------------------------------------------------------------
# Address Profile
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Future imports
from __future__ import annotations

# Python modules
from functools import partial
from threading import Lock
from typing import ClassVar, Self, cast

# Third-party modules
import cachetools
from mongoengine.document import Document
from mongoengine.fields import ListField, StringField

# NOC modules
from noc.core.model.decorator import on_delete_check
from noc.core.model.mixins.bi.document import DocumentBiSyncMixin
from noc.core.model.mixins.by_id.document import DocumentByIdMixin
from noc.core.model.mixins.by_name.document import DocumentByNameMixin
from noc.core.model.mixins.label import LabelMixin
from noc.core.model.mixins.model_id.base import ModelIdMixin
from noc.core.mongo.fields import ForeignKeyField, PlainReferenceField

from .remotesystem import RemoteSystem
from .style import Style
from .template import Template
from .workflow import Workflow

id_lock = Lock()


@on_delete_check(
    check=[
        ("ip.Address", "profile"),
        ("ip.Prefix", "default_address_profile"),
        ("ip.PrefixProfile", "default_address_profile"),
        ("sa.ManagedObjectProfile", "address_profile_interface"),
        ("sa.ManagedObjectProfile", "address_profile_management"),
        ("sa.ManagedObjectProfile", "address_profile_dhcp"),
        ("sa.ManagedObjectProfile", "address_profile_neighbor"),
        ("sa.ManagedObjectProfile", "address_profile_confdb"),
    ]
)
class AddressProfile(
    ModelIdMixin, DocumentByNameMixin, DocumentByIdMixin, DocumentBiSyncMixin, Document, LabelMixin
):
    meta = {"collection": "addressprofiles", "strict": False, "auto_create_index": False}
    _model_id = "ip.AddressProfile"
    enable_setting: ClassVar[str | None] = "enable_addressprofile"

    name = StringField(unique=True, required=True)
    description = StringField()
    # Address workflow
    workflow: Workflow = PlainReferenceField(
        Workflow, required=True, default=partial(Workflow.get_default_workflow, "ip.Address")
    )
    style: Style | None = ForeignKeyField(Style)
    # Template.subject to render Address.name
    name_template: Template | None = ForeignKeyField(Template)
    # Template.subject to render Address.fqdn
    fqdn_template: Template | None = ForeignKeyField(Template)
    # Send seen event to prefix
    seen_propagation_policy = StringField(choices=[("E", "Enable"), ("D", "Disable")], default="D")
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
        ap = AddressProfile.objects.filter(name=cls.DEFAULT_PROFILE_NAME).first()
        if not ap:
            wf = Workflow.get_default_workflow("ip.Address")
            if not wf:
                wf = Workflow.objects.filter(name=cls.DEFAULT_WORKFLOW_NAME).first()
            ap = cls(
                name=cls.DEFAULT_PROFILE_NAME,
                description="Default address profile",
                workflow=wf,
            )
            ap.save()
        return cast("Self", ap)

    def get_css_class(self) -> str | None:
        return self.style.get_css_class() if self.style else None
