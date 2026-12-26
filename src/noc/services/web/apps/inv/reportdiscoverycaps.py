# ---------------------------------------------------------------------
# inv.reportdiscoverycaps
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Third-party modules
from django import forms
from django.http import HttpRequest

# NOC modules
from noc.core.i18n import t
from noc.models.interface import Interface
from noc.models.managedobject import ManagedObject
from noc.models.managedobjectprofile import ManagedObjectProfile
from noc.models.pool import Pool
from noc.models.useraccess import UserAccess
from noc.services.web.base.simplereport import SimpleReport
from noc.services.web.base.user import logged_user


class ReportDiscoveryCapsApplication(SimpleReport):
    title = t("app-title-reportdiscoverycaps")

    def get_form(self):
        class ReportForm(forms.Form):
            pool = forms.ChoiceField(
                label=t("header-managed-objects-pool"),
                required=True,
                choices=[
                    *list(Pool.objects.order_by("name").scalar("id", "name")),
                    (None, "-" * 9),
                ],
            )
            obj_profile = forms.ModelChoiceField(
                label=t("header-managed-objects-profile"),
                required=False,
                queryset=ManagedObjectProfile.objects.order_by("name"),
            )

        return ReportForm

    def get_data(self, request: HttpRequest, pool=None, obj_profile=None, **kwargs):
        data = []
        if pool:
            pool = Pool.get_by_id(pool)
        else:
            pool = Pool.get_by_name("default")
        # Get all managed objects
        mos = ManagedObject.objects.filter(is_managed=True, pool=pool)
        if not logged_user(request).is_superuser:
            mos = ManagedObject.objects.filter(
                is_managed=True,
                pool=pool,
                administrative_domain__in=UserAccess.get_domains(logged_user(request)),
            )
        if obj_profile:
            mos = mos.filter(object_profile=obj_profile)
        columns = (
            t("header-managed-object-62561c"),
            t("header-address"),
            t("header-object"),
            t("header-capabilities"),
        )
        for mo in mos:
            mo.get_caps()
            data.append((mo.name, mo.address, t("msg-main"), ";".join(mo.get_caps())))
            for i in Interface.objects.filter(managed_object=mo):
                if i.type == "SVI":
                    continue
                data.append((mo.name, mo.address, i.name, ";".join(i.enabled_protocols)))
        return self.from_dataset(title=self.title, columns=columns, data=data)
