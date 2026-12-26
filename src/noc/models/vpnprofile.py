# ----------------------------------------------------------------------
# VPN Profile
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Future imports
from __future__ import annotations

# Python modules
from typing import TYPE_CHECKING, ClassVar

# Third-party modules
from mongoengine.document import Document
from mongoengine.errors import ValidationError
from mongoengine.fields import ListField, StringField

# NOC modules
from noc.core.model.decorator import on_delete_check
from noc.core.model.mixins.bi.document import DocumentBiSyncMixin
from noc.core.model.mixins.by_id.document import DocumentByIdMixin
from noc.core.model.mixins.label import LabelMixin
from noc.core.model.mixins.model_id.base import ModelIdMixin
from noc.core.mongo.fields import ForeignKeyField, PlainReferenceField

from .remotesystem import RemoteSystem
from .style import Style
from .template import Template
from .workflow import Workflow

if TYPE_CHECKING:  # for annotations
    from .prefixprofile import PrefixProfile


@on_delete_check(
    check=[
        ("vc.VPN", "profile"),
        ("ip.VRF", "profile"),
        ("sa.ManagedObjectProfile", "vpn_profile_interface"),
        ("sa.ManagedObjectProfile", "vpn_profile_mpls"),
        ("sa.ManagedObjectProfile", "vpn_profile_confdb"),
    ]
)
class VPNProfile(ModelIdMixin, DocumentByIdMixin, DocumentBiSyncMixin, Document, LabelMixin):
    meta = {"collection": "vpnprofiles", "strict": False, "auto_create_index": False}
    _model_id = "vc.VPNProfile"
    enable_setting: ClassVar[str | None] = "enable_vpn"

    name = StringField(unique=True, required=True)
    description = StringField()
    type = StringField(
        choices=[
            ("vrf", "VRF"),
            ("vxlan", "VxLAN"),
            ("vpls", "VPLS"),
            ("vll", "VLL"),
            ("evpn", "EVPN"),
            ("ipsec", "IPSec"),
            ("gre", "GRE"),
            ("ipip", "IP-IP"),
        ],
        default="vrf",
    )
    workflow: Workflow = PlainReferenceField(Workflow, required=True)
    # Template.subject to render VPN/VRF.name
    name_template: Template | None = ForeignKeyField(Template)
    style: Style | None = ForeignKeyField(Style)
    # For vrf type -- default prefix profile
    # Used to create AFI root prefixes
    default_prefix_profile: PrefixProfile = PlainReferenceField("ip.PrefixProfile", required=True)
    # Labels
    labels = ListField(StringField())
    effective_labels = ListField(StringField())
    # Integration with external NRI and TT systems
    # Reference to remote system object has been imported from
    remote_system: RemoteSystem | None = PlainReferenceField(RemoteSystem)
    # Object id in remote system
    remote_id = StringField()

    def __str__(self) -> str:
        return self.name

    def clean(self) -> None:
        if self.type == "vrf" and not self.default_prefix_profile:
            msg = "default_prefix_profile must be set for vrf type"
            raise ValidationError(msg)

    def get_css_class(self) -> str | None:
        return self.style.get_css_class() if self.style else None
