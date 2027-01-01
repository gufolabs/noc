# ---------------------------------------------------------------------
# SubInterface model
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Future imports
from __future__ import annotations

# Python modules
from collections.abc import Iterable, Iterator
from typing import Any, ClassVar

# Third-party modules
from mongoengine.document import Document
from mongoengine.fields import IntField, ListField, StringField

# NOC modules
from noc.config import config
from noc.core.adapters.get_interfaces import IGetInterfaces
from noc.core.change.decorator import change
from noc.core.model.decorator import on_delete, on_delete_check
from noc.core.model.mixins.by_id.document import DocumentByIdMixin
from noc.core.model.mixins.label import LabelMixin
from noc.core.model.mixins.model_id.base import ModelIdMixin
from noc.core.model.mixins.resource import ResourceMixin
from noc.core.mongo.fields import ForeignKeyField, PlainReferenceField

from .forwardinginstance import ForwardingInstance
from .interface import Interface
from .interfaceprofile import InterfaceProfile
from .l2domain import L2Domain
from .label import Label
from .managedobject import ManagedObject
from .project import Project
from .vlan import VLAN

SUBINTERFACE_AFI = IGetInterfaces.get_choices("interfaces.subinterfaces.enabled_afi")

SUBINTERFACE_PROTOCOLS = IGetInterfaces.get_choices("interfaces.subinterfaces.enabled_protocols")

TUNNEL_TYPES = IGetInterfaces.get_choices("interfaces.subinterfaces.tunnel.type")


@on_delete
@change(audit=False)
@on_delete_check(
    delete=[
        ("inv.L3Link", "subinterfaces"),
    ],
)
class SubInterface(ModelIdMixin, DocumentByIdMixin, ResourceMixin, Document, LabelMixin):
    meta = {
        "collection": "subinterfaces",
        "strict": False,
        "auto_create_index": False,
        "indexes": [
            ("managed_object", "ifindex"),
            ("managed_object", "vlan_ids"),
            "interface",
            "managed_object",
            "untagged_vlan",
            "tagged_vlans",
            "enabled_afi",
            "forwarding_instance",
            {"fields": ["ipv4_addresses"], "sparse": True},
            "labels",
            "effective_labels",
        ],
    }
    _model_id = "inv.SubInterface"
    enable_setting: ClassVar[str | None] = "enable_interface"
    resource_prefix: ClassVar[str | None] = "si"
    interface: Interface | None = PlainReferenceField(Interface)
    managed_object: ManagedObject | None = ForeignKeyField(ManagedObject)
    forwarding_instance: ForwardingInstance | None = PlainReferenceField(
        ForwardingInstance, required=False
    )
    l2_domain: L2Domain | None = PlainReferenceField(L2Domain, required=False)
    name = StringField()
    description = StringField(required=False)
    profile: InterfaceProfile = PlainReferenceField(
        InterfaceProfile, default=InterfaceProfile.get_default_profile
    )
    mtu = IntField(required=False)
    mac = StringField(required=False)
    vlan_ids = ListField(IntField(), default=[])
    enabled_afi = ListField(StringField(choices=[(x, x) for x in SUBINTERFACE_AFI]), default=[])  # ty: ignore[invalid-argument-type]
    ipv4_addresses = ListField(StringField(), default=[])
    ipv6_addresses = ListField(StringField(), default=[])
    iso_addresses = ListField(StringField(), default=[])
    vpi = IntField(required=False)
    vci = IntField(required=False)
    enabled_protocols = ListField(
        StringField(choices=[(x, x) for x in SUBINTERFACE_PROTOCOLS]),
        default=[],
    )
    untagged_vlan = IntField(required=False)
    tagged_vlans = ListField(IntField(), default=[])
    # ip_unnumbered_subinterface
    ifindex = IntField(required=False)
    # Tunnel services
    tunnel_type = StringField(choices=[(x, x) for x in TUNNEL_TYPES], required=False)
    tunnel_local_address = StringField(required=False)
    tunnel_remote_address = StringField(required=False)
    project: Project | None = ForeignKeyField(Project)
    # Labels
    labels = ListField(StringField())
    effective_labels = ListField(StringField())

    def __str__(self) -> str:
        return f"{self.managed_object.name} {self.name}" if self.managed_object else str(self.name)

    @property
    def allow_subinterface_metrics(self):
        return self.profile.subinterface_apply_policy != "D" and self.profile.metrics

    def iter_changed_datastream(self, changed_fields=None) -> Iterator[tuple[str, int]]:
        changed_fields = changed_fields or set()
        if config.datastream.enable_managedobject and self.managed_object is not None:
            yield "managedobject", self.managed_object.id
        if ("ipv4_addresses" in changed_fields or "id" in changed_fields) and (
            self.managed_object is not None
        ):
            yield "cfgtarget", self.managed_object.id

    def on_delete(self) -> None:
        from .activealarm import ActiveAlarm

        # Clear Alarm
        for aa in ActiveAlarm.objects.filter(
            managed_object=self.managed_object, vars__interface=self.name
        ):
            aa.clear_alarm("Delete Interface")

    @property
    def effective_vlan_domain(self):
        if self.l2_domain:
            return self.l2_domain
        return self.managed_object.l2_domain if self.managed_object else None

    def get_profile(self):
        if self.profile:
            return self.profile
        interface = self.interface
        return interface.profile if interface else None

    @classmethod
    def iter_effective_labels(cls, instance: SubInterface) -> Iterable[list[str]]:
        if instance.tagged_vlans:
            yield Label.get_effective_vlanfilter_labels(
                "subinterface_tagged_vlans", instance.tagged_vlans
            )
        if instance.untagged_vlan:
            yield Label.get_effective_vlanfilter_labels(
                "subinterface_untagged_vlan", [instance.untagged_vlan]
            )
        if instance.ipv4_addresses:
            yield Label.get_effective_prefixfilter_labels(
                "subinterface_ipv4_addresses", instance.ipv4_addresses
            )
        mo = instance.managed_object
        l2_domain = mo.get_effective_l2_domain() if mo is not None else None
        if instance.untagged_vlan and l2_domain:
            vlan = VLAN.get_by_vlan_num(l2_domain.id, instance.untagged_vlan)
            if vlan and vlan.vlan_role_label:
                yield [vlan.vlan_role_label]
        yield [f"noc::interface::afi::{afi.lower()}" for afi in instance.enabled_afi]

    @property
    def service(self):
        from .serviceinstance import ServiceInstance

        si = ServiceInstance.objects.filter(resources=self.as_resource()).first()
        if si:
            return si.service
        return None

    def as_resource(self, path: str | None = None) -> str:
        """
        Convert instance to the resource reference.

        Args:
            path: Ignored; a subinterface reference has no subcomponent path.

        Returns:
            Resource reference
        """
        return f"{self.resource_prefix}:{self.id}"

    def get_matcher_ctx(self) -> dict[str, Any]:
        return {
            "name": self.name,
            "description": self.description,
            "labels": list(self.effective_labels),
        }
