# ---------------------------------------------------------------------
# Style model model
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Future imports
from __future__ import annotations

# Python modules
from typing import Any

# Third-party modules
from django.db import models

# NOC modules
# NOC models
from noc.core.model.base import NOCModel
from noc.core.model.decorator import on_delete_check
from noc.core.model.mixins.by_id.model import ModelByIdMixin
from noc.core.model.mixins.model_id.base import ModelIdMixin


@on_delete_check(
    check=[
        ("inv.InterfaceProfile", "style"),
        ("sa.ManagedObjectProfile", "style"),
        ("crm.SubscriberProfile", "style"),
        ("crm.SupplierProfile", "style"),
        ("sla.SLAProfile", "style"),
        ("inv.CPEProfile", "style"),
        ("inv.NetworkSegmentProfile", "style"),
        ("inv.SensorProfile", "style"),
        ("ip.AddressProfile", "style"),
        ("ip.PrefixProfile", "style"),
        ("vc.VPNProfile", "style"),
        ("fm.AlarmSeverity", "style"),
        ("peer.ASProfile", "style"),
        ("phone.PhoneNumberProfile", "style"),
        ("phone.PhoneRangeProfile", "style"),
        ("fm.ActiveAlarm", "custom_style"),
        ("vc.VLANProfile", "style"),
        ("vc.L2DomainProfile", "style"),
    ]
)
class Style(ModelIdMixin, ModelByIdMixin, NOCModel):
    """
    CSS Style

    Attributes:
        name: Name
        font_color: Font Color
        background_color: Background Color
        bold: Bold
        italic: Italic
        underlined: Underlined
        is_active: Is Active
        description: Description
    """

    class Meta:
        ordering = ["name"]
        app_label = "main"
        db_table = "style"

    _model_id = "main.Style"

    name = models.CharField(max_length=64, unique=True)
    font_color = models.IntegerField(default=0)
    background_color = models.IntegerField(default=0xFFFFFF)
    bold = models.BooleanField(default=False)
    italic = models.BooleanField(default=False)
    underlined = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    description = models.TextField(null=True, blank=True)

    def __str__(self) -> str:
        return str(self.name)

    @property
    def style(self) -> dict[str, str]:
        """
        CSS Style
        """
        r = {
            "color": f"#{self.font_color:06X}",
            "background-color": f"#{self.background_color:06X}",
        }
        if self.bold:
            r["font-weight"] = "bold"
        if self.italic:
            r["font-style"] = "italic"
        if self.underlined:
            r["text-decoration"] = "underline"
        return r

    @property
    def css_class(self) -> str | None:
        return f"noc-color-{self.id}"

    def get_css_class(self) -> str | None:
        return self.css_class

    @classmethod
    def get_scheme(cls) -> dict[str, Any]:
        """
        Get schema snapshot.
        """

        def q(s: Style) -> dict[str, Any]:
            r = {"name": s.css_class}
            r.update(s.style)
            return r

        return {"style": [q(x) for x in Style.objects.filter(is_active=True)]}
