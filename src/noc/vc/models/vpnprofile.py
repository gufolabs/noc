# ----------------------------------------------------------------------
# VPN Profile
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Future imports
from __future__ import annotations

# Python modules
from threading import Lock

# Third-party modules
import cachetools
from bson import ObjectId
from mongoengine.document import Document
from mongoengine.errors import ValidationError
from mongoengine.fields import ListField, StringField

# NOC modules
from noc.core.model.decorator import on_delete_check
from noc.core.model.mixins.bi.document import DocumentBiSyncMixin
from noc.core.mongo.fields import ForeignKeyField, PlainReferenceField
from noc.main.models.label import Label
from noc.main.models.remotesystem import RemoteSystem
from noc.main.models.style import Style
from noc.main.models.template import Template
from noc.wf.models.workflow import Workflow

id_lock = Lock()


@Label.model
@on_delete_check(
    check=[
        ("vc.VPN", "profile"),
        ("ip.VRF", "profile"),
        ("sa.ManagedObjectProfile", "vpn_profile_interface"),
        ("sa.ManagedObjectProfile", "vpn_profile_mpls"),
        ("sa.ManagedObjectProfile", "vpn_profile_confdb"),
    ]
)
class VPNProfile(DocumentBiSyncMixin, Document):
    meta = {"collection": "vpnprofiles", "strict": False, "auto_create_index": False}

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
    workflow = PlainReferenceField(Workflow)
    # Template.subject to render VPN/VRF.name
    name_template = ForeignKeyField(Template)
    style = ForeignKeyField(Style)
    # For vrf type -- default prefix profile
    # Used to create AFI root prefixes
    default_prefix_profile = PlainReferenceField("ip.PrefixProfile")
    # Labels
    labels = ListField(StringField())
    # Integration with external NRI and TT systems
    # Reference to remote system object has been imported from
    remote_system = PlainReferenceField(RemoteSystem)
    # Object id in remote system
    remote_id = StringField()

    _id_cache = cachetools.TTLCache(maxsize=100, ttl=60)

    def __str__(self):
        return self.name

    @classmethod
    @cachetools.cached(_id_cache, lock=id_lock)
    def get_by_id(cls, oid: str | ObjectId) -> VPNProfile | None:
        return VPNProfile.objects.filter(id=oid).first()

    def clean(self) -> None:
        if self.type == "vrf" and not self.default_prefix_profile:
            msg = "default_prefix_profile must be set for vrf type"
            raise ValidationError(msg)

    @classmethod
    def can_set_label(cls, label):
        return Label.get_effective_setting(label, "enable_vpn")

    def get_css_class(self) -> str | None:
        return self.style.get_css_class() if self.style else None
