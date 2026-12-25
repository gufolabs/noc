# ---------------------------------------------------------------------
# Network Segment Profile
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Future imports

# Python modules
from collections.abc import Iterable
from typing import TYPE_CHECKING

# Third-party modules
from mongoengine.document import Document
from mongoengine.fields import (
    BooleanField,
    EmbeddedDocumentListField,
    IntField,
    StringField,
)

# NOC modules
from noc.core.model.decorator import on_delete_check, on_save
from noc.core.model.mixins.bi.document import DocumentBiSyncMixin
from noc.core.model.mixins.by_id.document import DocumentByIdMixin
from noc.core.model.mixins.model_id.base import ModelIdMixin
from noc.core.mongo.fields import ForeignKeyField, PlainReferenceField

from .partials.biocollisionpolicy import BioCollisionPolicy  # noqa: F401
from .partials.segmenttopologysettings import SegmentTopologySettings  # noqa: F401
from .partials.uplinkpolicysettings import UplinkPolicySettings  # noqa: F401
from .remotesystem import RemoteSystem
from .style import Style
from .template import Template

if TYPE_CHECKING:  # for annotations
    from .vlanprofile import VLANProfile

DEFAULT_UPLINK_POLICY = "seghier"


@on_delete_check(
    check=[
        ("inv.NetworkSegment", "profile"),
        ("inv.NetworkSegmentProfile", "autocreated_profile"),
        ("inv.NetworkSegmentProfile", "bio_collision_policy__calcified_profile"),
    ]
)
@on_save
class NetworkSegmentProfile(ModelIdMixin, DocumentByIdMixin, DocumentBiSyncMixin, Document):
    meta = {"collection": "networksegmentprofiles", "strict": False, "auto_create_index": False}
    _model_id = "inv.NetworkSegmentProfile"

    name = StringField(unique=True, required=True)
    description = StringField(required=False)
    # segment discovery interval
    discovery_interval = IntField(default=86400)
    # Segment style
    style: Style | None = ForeignKeyField(Style, required=False)
    # Restrict MAC discovery to management vlan
    mac_restrict_to_management_vlan = BooleanField(default=False)
    # Management vlan, to restrict MAC search for MAC topology discovery
    management_vlan = IntField(required=False, min_value=1, max_value=4095)
    # MVR VLAN
    multicast_vlan = IntField(required=False, min_value=1, max_value=4095)
    # Detect lost redundancy condition
    enable_lost_redundancy = BooleanField(default=False)
    # Horizontal transit policy
    horizontal_transit_policy = StringField(
        choices=[("E", "Always Enable"), ("C", "Calculate"), ("D", "Disable")], default="D"
    )
    # Default profile for autocreated children segments
    # (i.e. during autosegmentation)
    # Copy this segment profile otherwise
    autocreated_profile: NetworkSegmentProfile | None = PlainReferenceField("self")
    # List of enabled topology method
    # in order of preference (most preferable first)
    topology_methods = EmbeddedDocumentListField(SegmentTopologySettings)
    # List of uplink policies (most preferable first)
    uplink_policy = EmbeddedDocumentListField(UplinkPolicySettings)
    # Enable VLAN discovery for appropriative management objects
    enable_vlan = BooleanField(default=False)
    # Default VLAN profile for discovered VLANs
    default_vlan_profile: VLANProfile | None = PlainReferenceField("vc.VLANProfile")
    # Biosegmentation persistence
    is_persistent = BooleanField(default=True)
    # Biosegmentation collision policy
    bio_collision_policy = EmbeddedDocumentListField(BioCollisionPolicy)
    # Target segment name template on calcification
    # Applied to calcified profile
    calcified_name_template: Template | None = ForeignKeyField(Template)
    # Integration with external NRI and TT systems
    # Reference to remote system object has been imported from
    remote_system: RemoteSystem | None = PlainReferenceField(RemoteSystem)
    # Object id in remote system
    remote_id = StringField()

    def __str__(self) -> str:
        return self.name

    def on_save(self) -> None:
        if hasattr(self, "_changed_fields") and "discovery_interval" in self._changed_fields:
            from .networksegment import NetworkSegment

            for ns in NetworkSegment.objects.filter(profile=self.id):
                ns.ensure_discovery_jobs()

    def get_topology_methods(self):
        ml = getattr(self, "_topology_methods", None)
        if not ml:
            ml = [
                m.method
                for m in self.topology_methods
                if m.is_active and m not in ("custom", "handler")
            ]
            self._topology_methods = ml
        return ml

    def is_preferable_method(self, m1, m2) -> bool:
        """
        Returns True if m1 topology discovery method is
        preferable over m2
        """
        if not m2:
            # Always override unknown method
            return True
        if m1 == m2:
            # Method can refine itself
            return True
        try:
            methods = self.get_topology_methods()
            i1 = methods.index(m1)
            i2 = methods.index(m2)
        except ValueError:
            return False
        return i1 <= i2

    def iter_uplink_policy(self) -> Iterable[str]:
        """
        Yields all enabled uplinks policies in order of preference
        """
        n = 0
        for p in self.uplink_policy:
            if p.is_active:
                yield p.method
                n += 1
        if not n:
            yield DEFAULT_UPLINK_POLICY

    def get_css_class(self) -> str | None:
        return self.style.get_css_class() if self.style else None
