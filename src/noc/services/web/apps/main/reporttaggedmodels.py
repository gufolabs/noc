# ---------------------------------------------------------------------
# Tagged Models Report
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from contextlib import suppress

# Third-party modules
from django.db import models as django_models

# NOC modules
from noc.core.i18n import t
from noc.models import get_model, iter_model_id
from noc.services.web.base.simplereport import SimpleReport


class ReportTaggedModels(SimpleReport):
    title = t("app-title-reporttaggedmodels")

    def get_data(self, **kwargs):
        seen = set()
        for model_id in list(iter_model_id()):
            obj = get_model(model_id)
            with suppress(Exception):
                if issubclass(obj, django_models.Model) and hasattr(obj, "tags"):
                    seen.add(obj)
        data = sorted((m._meta.app_label, m._meta.verbose_name) for m in seen)
        return self.from_dataset(
            title=self.title, columns=[t("header-module"), t("header-model")], data=data
        )
