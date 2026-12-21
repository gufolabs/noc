# ----------------------------------------------------------------------
# wf.wfmigration application
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules
from noc.core.i18n import t
from noc.models.wfmigration import WFMigration
from noc.services.web.base.extdocapplication import ExtDocApplication


class WFMigrationApplication(ExtDocApplication):
    """
    WFMigration application
    """

    title = t("app-title-wfmigration")
    menu = [t("app-group-setup"), t("nav-wfmigration")]
    model = WFMigration
