# ----------------------------------------------------------------------
# vc.vpn application
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules
from noc.core.i18n import t
from noc.models.vpn import VPN
from noc.services.web.base.extdocapplication import ExtDocApplication
from noc.services.web.base.mixins.state import StateMixin


class VPNApplication(StateMixin, ExtDocApplication):
    """
    VPN application
    """

    title = t("app-title-vpn")
    menu = [t("nav-vpn")]
    model = VPN
