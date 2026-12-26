# ----------------------------------------------------------------------
# Prefix Profile
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Future imports

# Python modules
from functools import partial
from threading import Lock
from typing import ClassVar, Self, cast

# Third-party modules
import cachetools
from mongoengine.document import Document
from mongoengine.fields import (
    BooleanField,
    DateTimeField,
    EmbeddedDocumentListField,
    ListField,
    ReferenceField,
    StringField,
)

# NOC modules
from noc.core.model.decorator import on_delete_check, on_save
from noc.core.model.mixins.bi.document import DocumentBiSyncMixin
from noc.core.model.mixins.by_id.document import DocumentByIdMixin
from noc.core.model.mixins.label import LabelMixin
from noc.core.model.mixins.model_id.base import ModelIdMixin
from noc.core.mongo.fields import ForeignKeyField, PlainReferenceField
from noc.core.scheduler.job import Job

from .addressprofile import AddressProfile
from .partials.prefixprofile_poolitem import PoolItem  # noqa: F401
from .remotesystem import RemoteSystem
from .style import Style
from .template import Template
from .workflow import Workflow

id_lock = Lock()


@on_save
@on_delete_check(
    check=[
        ("ip.Prefix", "profile"),
        ("sa.ManagedObjectProfile", "prefix_profile_interface"),
        ("sa.ManagedObjectProfile", "prefix_profile_neighbor"),
        ("sa.ManagedObjectProfile", "prefix_profile_confdb"),
        ("vc.VPNProfile", "default_prefix_profile"),
        ("peer.ASProfile", "prefix_profile_whois_route"),
    ]
)
class PrefixProfile(ModelIdMixin, DocumentByIdMixin, DocumentBiSyncMixin, Document, LabelMixin):
    meta = {"collection": "prefixprofiles", "strict": False, "auto_create_index": False}
    _model_id = "ip.PrefixProfile"
    enable_setting: ClassVar[str | None] = "enable_prefixprofile"

    name = StringField(unique=True, required=True)
    description = StringField()
    # Enable nested Address discovery
    # via ARP cache
    enable_ip_discovery = BooleanField(default=False)
    # Enable nested Addresses discovery
    # via active PING probes
    enable_ip_ping_discovery = BooleanField(default=False)
    # Timestamp of last ip discovery synced
    ip_ping_discovery_last_run = DateTimeField()
    # Enable nested prefix discovery
    enable_prefix_discovery = BooleanField(default=False)
    # Prefix workflow
    workflow: Workflow = PlainReferenceField(
        Workflow, required=True, default=partial(Workflow.get_default_workflow, "ip.PrefixProfile")
    )
    style: Style | None = ForeignKeyField(Style)
    pools = EmbeddedDocumentListField(PoolItem)
    # Template.subject to render Prefix.name
    name_template: Template | None = ForeignKeyField(Template)
    default_address_profile: AddressProfile | None = ReferenceField(AddressProfile, required=False)
    # Discovery policies
    prefix_discovery_policy = StringField(choices=[("E", "Enable"), ("D", "Disable")], default="D")
    address_discovery_policy = StringField(choices=[("E", "Enable"), ("D", "Disable")], default="D")
    # Send seen event to parent
    seen_propagation_policy = StringField(
        choices=[("P", "Propagate"), ("E", "Enable"), ("D", "Disable")], default="P"
    )
    # Include/Exclude broadcast & network addresses from prefix
    prefix_special_address_policy = StringField(
        choices=[("I", "Include"), ("X", "Exclude")], default="X"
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

    def on_save(self) -> None:
        self.ensure_ip_discovery_job()

    @classmethod
    @cachetools.cached(_default_cache, lock=id_lock)
    def get_default_profile(cls) -> Self:
        pp = AddressProfile.objects.filter(name=cls.DEFAULT_PROFILE_NAME).first()
        if not pp:
            wf = Workflow.get_default_workflow("ip.Prefix")
            if not wf:
                wf = Workflow.objects.filter(name=cls.DEFAULT_WORKFLOW_NAME).first()
            pp = cls(
                name=cls.DEFAULT_PROFILE_NAME,
                description="Default prefix profile",
                workflow=wf,
            )
            pp.save()
        return cast("Self", pp)

    def ensure_ip_discovery_job(self) -> None:
        # NOC modules
        from noc.services.discovery.jobs.ipping.address import JCLS_IPPING_PREFIX

        if self.enable_ip_ping_discovery:
            Job.submit(
                "scheduler",
                JCLS_IPPING_PREFIX,
                key=str(self.id),
                data={"profile_id": str(self.id)},
            )
        else:
            Job.remove(
                "scheduler",
                JCLS_IPPING_PREFIX,
                key=str(self.id),
            )
            # PrefixProfile.objects.filter(id=self.id).update(ip_ping_discovery_last_run=None)

    def get_css_class(self) -> str | None:
        return self.style.get_css_class() if self.style else None
