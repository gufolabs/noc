# ---------------------------------------------------------------------
# pm.metrictype application
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.core.i18n import t
from noc.pm.models.metrictype import MetricType
from noc.services.web.base.extdocapplication import CategoryTreeMixin, ExtDocApplication


class MetricTypeApplication(CategoryTreeMixin, ExtDocApplication):
    """
    MetricType application
    """

    title = t("app-title-metrictype")
    menu = [t("app-group-setup"), t("nav-metrictype")]
    model = MetricType
    query_condition = "icontains"
    query_fields = ["name", "description"]
