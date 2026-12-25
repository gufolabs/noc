# ---------------------------------------------------------------------
# Pool model
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Future imports
from __future__ import annotations

# Python modules
import threading
import time
from typing import ClassVar

# Third-party modules
from mongoengine.document import Document
from mongoengine.fields import IntField, ListField, StringField

# NOC modules
from noc.core.change.decorator import change
from noc.core.model.decorator import on_delete_check
from noc.core.model.mixins.bi.document import DocumentBiSyncMixin
from noc.core.model.mixins.by_id.document import DocumentByIdMixin
from noc.core.model.mixins.by_name.document import DocumentByNameMixin
from noc.core.model.mixins.label import LabelMixin
from noc.core.model.mixins.model_id.base import ModelIdMixin

# NOC Modules

id_lock = threading.Lock()


@change
@on_delete_check(
    check=[
        ("sa.AdministrativeDomain", "default_pool"),
        ("sa.DiscoveredObject", "pool"),
        ("sa.ObjectDiscoveryRule", "network_ranges__pool"),
        ("sa.ManagedObject", "pool"),
        ("sa.ManagedObject", "fm_pool"),
        ("inv.CPEProfile", "object_pool"),
        # ("fm.EscalationItem", "administrative_domain")
    ],
    clean_lazy_labels="pool",
)
class Pool(
    ModelIdMixin, DocumentByNameMixin, DocumentByIdMixin, DocumentBiSyncMixin, Document, LabelMixin
):
    _model_id = "main.Pool"
    label_category: ClassVar[str | None] = "pool"
    label_match_ops: ClassVar[set[str] | None] = {"="}
    _name_cache_maxsize: ClassVar[int] = 1000
    meta = {"collection": "pools", "strict": False, "auto_create_index": False}

    name = StringField(unique=True, min_length=1, max_length=16, regex="^[0-9a-zA-Z]{1,16}$")
    description = StringField()
    discovery_reschedule_limit = IntField(default=50)

    reschedule_lock = threading.Lock()
    effective_labels = ListField(StringField())
    reschedule_ts = {}  # pool id -> timestamp

    def __str__(self) -> str:
        return str(self.name)

    @classmethod
    def get_default_fm_pool(cls) -> Pool | None:
        p = Pool.get_by_name("default")
        if p:
            return p
        return Pool.objects.filter().order_by("id").first()

    def get_delta(self) -> float:
        """
        Get delta for next discovery,
        Limit runs to discovery_reschedule_limit tasks
        """
        t = time.time()
        dt = 1.0 / float(self.discovery_reschedule_limit)
        with self.reschedule_lock:
            lt = self.reschedule_ts.get(self.id)
            if lt and lt > t:
                delta = lt - t
            else:
                delta = 0
            self.reschedule_ts[self.id] = t + dt
        return delta
