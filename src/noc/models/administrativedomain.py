# ----------------------------------------------------------------------
# AdministrativeDomain
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Future imports
from __future__ import annotations

# Python modules
from collections.abc import Iterator
from threading import Lock
from typing import TYPE_CHECKING, ClassVar

# Third-party modules
import cachetools
from django.contrib.postgres.fields import ArrayField
from django.db import models

# NOC modules
from noc.config import config
from noc.core.change.decorator import change
from noc.core.model.base import NOCModel
from noc.core.model.decorator import on_delete_check, on_init, tree
from noc.core.model.fields import DocumentReferenceField
from noc.core.model.mixins.bi.model import ModelBiSyncMixin
from noc.core.model.mixins.by_id.model import ModelByIdMixin
from noc.core.model.mixins.label import LabelMixin
from noc.core.model.mixins.model_id.base import ModelIdMixin

from .pool import Pool
from .remotesystem import RemoteSystem
from .template import Template

id_lock = Lock()
_path_cache = cachetools.TTLCache(maxsize=1000, ttl=60)


@tree(field="parent")
@on_init
@change
@on_delete_check(
    check=[
        ("cm.ObjectNotify", "administrative_domain"),
        # ("fm.EscalationItem", "administrative_domain"),
        ("sa.GroupAccess", "administrative_domain"),
        ("sa.ManagedObject", "administrative_domain"),
        ("sa.UserAccess", "administrative_domain"),
        ("sa.AdministrativeDomain", "parent"),
        ("maintenance.Maintenance", "administrative_domain"),
        ("phone.PhoneNumber", "administrative_domain"),
        ("phone.PhoneRange", "administrative_domain"),
    ],
    clean_lazy_labels="adm_domain",
)
class AdministrativeDomain(ModelIdMixin, ModelByIdMixin, ModelBiSyncMixin, NOCModel, LabelMixin):
    """
    Administrative Domain

    Attributes:
        name: Name
        description: Description
        parent: Parent
    """

    class Meta:
        db_table = "administrativedomain"
        app_label = "sa"
        ordering = ["name"]

    _model_id = "sa.AdministrativeDomain"
    enable_setting: ClassVar[str | None] = "enable_administrativedomain"
    label_category: ClassVar[str | None] = "adm_domain"
    label_match_ops: ClassVar[set[str] | None] = {"=", "<"}

    name = models.CharField(max_length=255, unique=True)
    parent: AdministrativeDomain | None = models.ForeignKey(
        "self", null=True, blank=True, on_delete=models.CASCADE
    )
    description = models.TextField(null=True, blank=True)
    default_pool: Pool | None = DocumentReferenceField(Pool, null=True, blank=True)
    # Biosegmentation settings
    bioseg_floating_name_template: Template | None = models.ForeignKey(
        Template, null=True, blank=True, on_delete=models.CASCADE
    )
    bioseg_floating_parent_segment: NetworkSegment | None = DocumentReferenceField(
        "inv.NetworkSegment", null=True, blank=True
    )
    # Integration with external NRI systems
    # Reference to remote system object has been imported from
    remote_system: RemoteSystem | None = DocumentReferenceField(RemoteSystem, null=True, blank=True)
    # Object id in remote system
    remote_id = models.CharField(max_length=64, null=True, blank=True)

    labels = ArrayField(models.CharField(max_length=250), blank=True, null=True, default=list)
    effective_labels = ArrayField(
        models.CharField(max_length=250), blank=True, null=True, default=list
    )

    _nested_cache = cachetools.TTLCache(maxsize=1000, ttl=60)

    def __str__(self) -> str:
        return self.name

    def iter_changed_datastream(self, changed_fields=None) -> Iterator[tuple[str, int]]:
        if config.datastream.enable_administrativedomain:
            yield "administrativedomain", self.id

    @cachetools.cached(_path_cache, key=lambda s: s.id, lock=id_lock)
    def get_path(self):
        """
        Returns list of parent administrative domain ids
        """
        if self.parent:
            return [*self.parent.get_path(), self.id]
        return [self.id]

    def get_default_pool(self):
        if self.default_pool:
            return self.default_pool
        if self.parent:
            return self.parent.get_default_pool()
        return None

    def get_nested(self):
        """
        Returns list of nested administrative domains
        """
        r = [self]
        for d in AdministrativeDomain.objects.filter(parent=self):
            r += d.get_nested()
        return r

    @classmethod
    @cachetools.cached(_nested_cache, lock=id_lock)
    def get_nested_ids(cls, administrative_domain):
        # Third-party modules
        from django.db import connection

        if hasattr(administrative_domain, "id"):
            administrative_domain = administrative_domain.id
        cursor = connection.cursor()
        cursor.execute(
            f"""
            WITH RECURSIVE r AS (
                 SELECT id, parent_id
                 FROM administrativedomain
                 WHERE id = {int(administrative_domain)}
                 UNION
                 SELECT ad.id, ad.parent_id
                 FROM administrativedomain ad JOIN r ON ad.parent_id = r.id
            )
            SELECT id FROM r
        """
        )
        return [r[0] for r in cursor]

    @property
    def has_children(self) -> bool:
        return bool(AdministrativeDomain.objects.filter(parent=self.id))

    def get_bioseg_floating_name(self, object) -> str | None:
        if self.bioseg_floating_name_template:
            return self.bioseg_floating_name_template.render_body(object=object)
        if self.parent:
            return self.parent.get_bioseg_floating_name(object)
        return None

    def get_bioseg_floating_parent_segment(self) -> NetworkSegment | None:
        if self.bioseg_floating_parent_segment:
            return self.bioseg_floating_parent_segment
        if self.parent:
            return self.parent.get_bioseg_floating_parent_segment()
        return None

    @property
    def level(self) -> int:
        """
        Return level
        """
        if not self.parent:
            return 0
        return len(self.get_path()) - 1  # self

    @classmethod
    def iter_lazy_labels(cls, instance: AdministrativeDomain):
        for ad in AdministrativeDomain.objects.filter(id__in=instance.get_path()):
            if ad == instance:
                yield f"noc::adm_domain::{ad.name}::="
            yield f"noc::adm_domain::{ad.name}::<"


if TYPE_CHECKING:
    from .networksegment import NetworkSegment  # noqa: I001
