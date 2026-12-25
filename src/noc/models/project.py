# ---------------------------------------------------------------------
# Project models
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Future imports
from __future__ import annotations

# Third-party modules
from django.db import models

# NOC modules
from noc.core.model.base import NOCModel
from noc.core.model.decorator import on_delete_check
from noc.core.model.fields import DocumentReferenceField
from noc.core.model.mixins.bi.model import ModelBiSyncMixin
from noc.core.model.mixins.by_id.model import ModelByIdMixin
from noc.core.model.mixins.model_id.base import ModelIdMixin
from noc.core.topology.types import ShapeOverlayForm, ShapeOverlayPosition

from .glyph import Glyph
from .remotesystem import RemoteSystem


@on_delete_check(
    check=[
        ("crm.Subscriber", "project"),
        ("crm.Supplier", "project"),
        ("dns.DNSZone", "project"),
        ("inv.Channel", "project"),
        ("inv.Interface", "project"),
        ("inv.SubInterface", "project"),
        ("ip.Address", "project"),
        ("ip.Prefix", "project"),
        ("ip.VRF", "project"),
        ("peer.AS", "project"),
        ("peer.ASSet", "project"),
        ("peer.Peer", "project"),
        ("phone.PhoneNumber", "project"),
        ("phone.PhoneRange", "project"),
        ("sa.ManagedObject", "project"),
        ("vc.VPN", "project"),
        ("vc.VLAN", "project"),
    ]
)
class Project(ModelIdMixin, ModelByIdMixin, ModelBiSyncMixin, NOCModel):
    """
    Projects are used to track investment projects expenses and profits

    Attributes:
        code: Code
        name: Name
        description: Description
        shape_overlay_position: S.O. Position
        shape_overlay_form: S.O. Form
    """

    class Meta:
        app_label = "project"
        db_table = "project"

    _model_id = "project.Project"

    code = models.CharField(max_length=256, unique=True)
    name = models.CharField(max_length=256)
    description = models.TextField(null=True, blank=True)
    shape_overlay_glyph: Glyph | None = DocumentReferenceField(Glyph, null=True, blank=True)
    shape_overlay_position = models.CharField(
        max_length=2,
        choices=[(x.value, x.value) for x in ShapeOverlayPosition],
        null=True,
        blank=True,
    )
    shape_overlay_form = models.CharField(
        max_length=1,
        choices=[(x.value, x.value) for x in ShapeOverlayForm],
        null=True,
        blank=True,
    )
    # Integration with external NRI systems
    # Reference to remote system object has been imported from
    remote_system: RemoteSystem | None = DocumentReferenceField(RemoteSystem, null=True, blank=True)
    # Object id in remote system
    remote_id = models.CharField(max_length=64, null=True, blank=True)

    def __str__(self) -> str:
        return str(self.code)
