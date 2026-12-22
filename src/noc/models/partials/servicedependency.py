# ----------------------------------------------------------------------
# ServiceDependency
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Future imports
from __future__ import annotations

# Python modules
from typing import TYPE_CHECKING

# Third-party modules
from jinja2 import Template
from mongoengine.document import EmbeddedDocument
from mongoengine.fields import (
    BooleanField,
    EnumField,
    IntField,
    ReferenceField,
    StringField,
)

# NOC modules
from noc.core.mongo.fields import PlainReferenceField
from noc.models.resourcegroup import ResourceGroup
from noc.models.types.servicestatus import Status

if TYPE_CHECKING:
    # NOC modules
    from noc.models.service import Service


class ServiceDependency(EmbeddedDocument):
    """
    Service dependency status
    Attributes:
        service: Service from dependent status
        group: Group for dependent status (client)
        type: Dependency type:
            * service - for dependent service or group as client
            * group - for aggregating service or service group
            * parent - for overwrite parent dependent
            * children - for overwrite children dependent
        oper_status_transfer:
            * Disable - Not Transfer
            * Send - Send Own Status
            * Received - Received Own Status
            * Both - Send and Received Status
        min_status: Min Status value receive
        max_status: Max Status value receive
        set_status: Overwrite dependent status
        weight: Dependent weight (used for calculate own status)
        ignore: Ignore Dependent for calculate own status
    """

    meta = {"strict": False, "auto_create_index": False}

    service: Service | None = PlainReferenceField("sa.Service", required=False)
    # Add to effective group, check group of client
    group: ResourceGroup | None = ReferenceField(ResourceGroup, required=False)
    type = StringField(
        choices=[
            ("S", "Service (Using)"),
            ("C", "Client (Using)"),
            # ("G", "Service Group (Using)"),
            ("U", "Parent (UP)"),
            ("D", "Children (Down)"),
        ],
        default="S",
    )
    # Status
    oper_status_transfer = StringField(
        choices=[
            ("D", "Disable"),
            ("S", "Send"),
            ("R", "Received"),
            ("B", "Both"),
        ],
        default="D",
    )
    min_status = EnumField(Status, required=False)
    max_status = EnumField(Status, required=False)
    set_status = EnumField(Status, required=False)
    weight: int = IntField(min_value=0)
    # is_fatal = BooleanField(default=False)
    #
    register_instance: bool = BooleanField(default=False)  # Find Instance
    include_resources: bool = BooleanField(default=False)
    # match_labels: List[str] = ListField(StringField(required=True))
    # Instance EndPoint
    name_template = StringField()  # Instance Template ?
    port_range = StringField()
    active_instances = IntField(min_value=1)
    reserve_instances = IntField(min_value=0)
    # type - endpoint
    # pool: "Pool" = PlainReferenceField(Pool, required=False)
    # Propagate admin status
    # propagate_status = BooleanField(default=False)
    # ignore = BooleanField(default=False)

    def is_match_status(self, status: Status) -> bool:
        # port ?
        if self.min_status and status < self.min_status:
            return False
        return not (self.max_status and status > self.max_status)

    def get_names(self, me: Service, connected: Service) -> list[str]:
        """Gen Connected instance name"""
        r = {""}
        if not self.name_template:
            return list(r)
        tmpl: Template = Template(self.name_template)
        for num in range(self.active_instances):
            r.add(tmpl.render(num=num, me=me, connected=connected))
        return sorted(r)

    def is_match_service(self, svc: Service) -> bool:
        """port ?"""
        if self.service and self.service.id == svc.id:
            return True
        return self.group and self.group.id in svc.effective_service_groups
