# ----------------------------------------------------------------------
# vc.vlanprofile application
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules
from noc.core.i18n import t
from noc.models.vlanprofile import VLANProfile
from noc.services.web.base.extdocapplication import ExtDocApplication


class VLANProfileApplication(ExtDocApplication):
    """
    VLANProfile application
    """

    title = t("app-title-vlanprofile")
    menu = [t("app-group-setup"), t("nav-vlanprofile")]
    model = VLANProfile
