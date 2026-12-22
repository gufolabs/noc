# ----------------------------------------------------------------------
# ManagedObjectManager
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from django.db.models import (
    BooleanField,
    Case,
    Manager,
    OuterRef,
    Subquery,
    Value,
    When,
)
from django.db.models.query_utils import Q

# NOC modules
from noc.core.diagnostic.hub import (
    ALARM_DIAG,
    SA_DIAG,
)


class ManagedObjectManager(Manager):
    """QuerySet manager for ManagedObject class to add non-database fields.

    A @property in the model cannot be used because QuerySets (eg. return
    value from .all()) are directly tied to the database Fields -
    this does not include @property attributes."""

    def get_queryset(self):
        """Overrides the models.Manager method"""
        # NOC modules
        from noc.models.partials.managedobjectstatus import ManagedObjectStatus

        # qs = super().get_queryset().annotate(cli_state=F("diagnostics__CLI__state"))
        return (
            super()
            .get_queryset()
            .annotate(
                avail_status=Subquery(
                    ManagedObjectStatus.objects.filter(managed_object=OuterRef("id")).values(
                        "status"
                    )
                ),
                # Watchers
                is_managed=Case(
                    When(Q(diagnostics__SA__state="enabled"), then=Value(True)),
                    default=Value(False),
                    output_field=BooleanField(),
                ),
                has_sa=Case(
                    When(**{f"diagnostics__{SA_DIAG}__state": "blocked", "then": Value(False)}),
                    default=Value(True),
                    output_field=BooleanField(),
                ),
                has_alarm=Case(
                    When(**{f"diagnostics__{ALARM_DIAG}__state": "blocked", "then": Value(False)}),
                    default=Value(True),
                    output_field=BooleanField(),
                ),
            )
        )
