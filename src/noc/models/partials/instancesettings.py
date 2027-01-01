# ----------------------------------------------------------------------
# InstanceSettings
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from mongoengine.document import EmbeddedDocument
from mongoengine.fields import (
    BooleanField,
    EnumField,
    IntField,
    ListField,
    ReferenceField,
    StringField,
)

# NOC modules
from noc.core.models.serviceinstanceconfig import (
    InstanceType,
    ServiceInstanceConfig,
    ServiceInstanceTypeConfig,
)
from noc.core.mongo.fields import PlainReferenceField

from ..capability import Capability
from ..resourcegroup import ResourceGroup


class InstanceSettings(EmbeddedDocument):
    """
    Rules for Resource to Instance map.
    Attributes:
        # type:
        #     * AS Service - on local instance
        #     * AS Client - create binding instance
        instance_type: global_id/resources
            * L2 (MAC) - interface, vlan
            * L3 (IP + Port ? pool) - interface, subinterface, vlan
            * OS Process (ManagedObject + Pid|Name) - L3
            * Chanel - Interface, BGP Peer

        only_one_instance: Instance only one object (if more - replace)
        allow_manual: Allow manual binding instance
        send_approve: Send Resource Approve if bind to Instance   # Reserved ?
        allow_resources: Resource Codes Allowed to bind
        allow_register: Allow register instance for Discovery
        ttl: Time to remove instance without sources
    """

    meta = {"strict": False, "auto_create_index": False}

    # provide = StringField(choices=[("C", "AS Client"), ("S", "AS Service")], default="S")
    instance_type: InstanceType = EnumField(InstanceType, default=InstanceType.OTHER, required=True)
    allow_manual: bool = BooleanField(default=False)
    only_one_instance = BooleanField(default=True)  # Allow bind multiple resources
    allow_resources: list[str] = ListField(
        StringField(choices=[("si", "SubInterface"), ("if", "Interface")])  # ty: ignore[invalid-argument-type]
    )
    send_approve: bool = BooleanField(default=False)
    allow_register: bool = BooleanField(default=False)
    asset_group: bool = PlainReferenceField(ResourceGroup, required=False)
    network_type: str = StringField(
        choices=[  # ty: ignore[invalid-argument-type]
            ("A", "Access"),
            ("P", "Peer"),
            ("E", "Enhanced"),
        ]
    )
    ttl: int = IntField(min_value=0, default=0)
    refs_caps: Capability = ReferenceField(Capability)
    name: str = StringField(required=False)
    # Weight for calculate Alarm
    weight: int = IntField(default=0)
    checks: list[str] = ListField(StringField())
    # Update Instance Status from resource
    # update_status = BooleanField(default=False)

    def __str__(self) -> str:
        if self.refs_caps:
            return f"{self.instance_type} ({self.refs_caps.name}): {self.name}"
        return f"{self.instance_type}: {self.name}"

    def get_config(self) -> ServiceInstanceTypeConfig:
        return ServiceInstanceTypeConfig(
            allow_manual=self.allow_manual,
            only_one_instance=self.only_one_instance,
            allow_resources=self.allow_resources,
            send_approve=self.send_approve,
            allow_register=self.allow_register,
            ttl=self.ttl,
            refs_caps=self.refs_caps,
        )

    def get_instance_type(self) -> type[ServiceInstanceConfig]:
        return ServiceInstanceConfig.get_type(self.instance_type)
