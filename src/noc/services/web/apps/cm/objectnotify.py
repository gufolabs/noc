# ---------------------------------------------------------------------
# ObjectNotify Manager
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.core.i18n import t
from noc.models.objectnotify import ObjectNotify
from noc.services.web.base.extmodelapplication import ExtModelApplication


class ObjectNotifyApplication(ExtModelApplication):
    title = t("app-title-objectnotify")
    menu = [t("app-group-setup"), t("nav-objectnotify")]
    glyph = "flag-o"
    model = ObjectNotify
