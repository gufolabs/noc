# ----------------------------------------------------------------------
# ManagedObjectWatchers
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
from typing import Any, Self

# Third-party modules
import orjson
from django.db.models import (
    CASCADE,
    BooleanField,
    CharField,
    DateTimeField,
    ForeignKey,
    JSONField,
    TextChoices,
)

# NOC modules
from noc.core.model.base import NOCModel
from noc.core.model.decorator import on_save
from noc.core.model.mixins.model_id.base import ModelIdMixin
from noc.core.watchers.types import ObjectEffect, WatchItem

from ..managedobject import ManagedObject


@on_save
class ManagedObjectWatchers(ModelIdMixin, NOCModel):
    """
    Attributes:
        effect: Effect
        key: Effect Key
        after: Activate after time
        remote_system: Effect Key
        managed_object: Managed Object
    """

    class Meta:
        db_table = "managedobjectwatchers"
        app_label = "sa"
        # For Maintenance
        unique_together = [("managed_object", "effect", "key", "remote_system")]

    _model_id = "sa.ManagedObjectWatchers"

    class ObjectEffect(TextChoices):
        SUBSCRIPTION = "subscription", "Subscription"
        MAINTENANCE = "maintenance", "Maintenance"
        WF_EVENT = "wf_event", "WF Event"
        WIPING = "wiping", "Wiping"
        SUSPEND_JOB = "suspend_job", "Suspend Job"
        DIAGNOSTIC_CHECK = "diagnostic_check", "Diagnostic Check"

    managed_object = ForeignKey(
        ManagedObject,
        unique=False,
        primary_key=False,
        on_delete=CASCADE,
    )
    effect = CharField(
        choices=ObjectEffect.choices,
        max_length=20,
        blank=False,
        null=False,
    )
    key: str = CharField(max_length=64, blank=True, null=False)
    once: bool = BooleanField(default=True)
    wait_avail: bool = BooleanField(default=False)
    after = DateTimeField(auto_now_add=False, blank=True, null=True)
    # Before Postgres 15 nulls not equals. It and unique constraints not worked for NULL value
    remote_system = CharField(max_length=24, blank=True, null=False)
    args: dict[str, Any] = JSONField(default=dict)

    @property
    def item(self) -> WatchItem:
        """"""
        return WatchItem(
            effect=ObjectEffect(self.effect),
            key=self.key or None,
            once=self.once,
            wait_avail=self.wait_avail,
            remote_system=self.remote_system,
            after=self.after or None,
            args=self.args or None,
        )

    @classmethod
    def from_item(cls, managed_object, item: WatchItem) -> Self:
        return cls(
            managed_object=managed_object,
            effect=item.effect.value,
            key=item.key or "",
            remote_system=item.remote_system or "",
            once=item.once,
            wait_avail=item.wait_avail,
            after=item.after,
            args=item.args or None,
        )

    @classmethod
    def update_bulk(cls, updated: dict[int, list[WatchItem]]) -> None:
        """Update bulk query"""
        # Third-party modules
        from django.db import connection as pg_connection

        # NOC modules
        from noc.core.dbutil import execute_values

        bulk = []
        for oid, items in updated.items():
            for ii in items:
                aa = orjson.dumps(ii.args or {}).decode()
                bulk.append(
                    (
                        int(oid),
                        ii.effect.value,
                        ii.key or "",
                        ii.once,
                        ii.wait_avail,
                        ii.after or None,
                        aa,
                        str(ii.remote_system.id) if ii.remote_system else "",
                    )
                )
        cursor = pg_connection.cursor()
        execute_values(
            cursor,
            """
            INSERT INTO managedobjectwatchers as ow
            (managed_object_id, effect, key, once, wait_avail, after, args, remote_system) VALUES %s
            ON CONFLICT ON CONSTRAINT sa_managedobjectwatchers_uniques DO UPDATE
            SET once=EXCLUDED.once, wait_avail=EXCLUDED.wait_avail, after=EXCLUDED.after,
                remote_system=EXCLUDED.remote_system, args=EXCLUDED.args::jsonb
            """,
            bulk,
            page_size=1000,
        )
