# ---------------------------------------------------------------------
# AlarmSeverity model
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Future imports
from __future__ import annotations

# Python modules
import itertools
from threading import Lock
from typing import ClassVar

# Third-party modules
import cachetools
from mongoengine.document import Document
from mongoengine.fields import IntField, StringField, UUIDField

# NOC modules
from noc.core.collection.config import CollectionConfig
from noc.core.model.decorator import on_delete_check
from noc.core.model.mixins.by_code.document import DocumentByCodeMixin
from noc.core.model.mixins.by_id.document import DocumentByIdMixin
from noc.core.model.mixins.collection import CollectionMixin
from noc.core.model.mixins.model_id.base import ModelIdMixin
from noc.core.mongo.fields import ForeignKeyField
from noc.core.prettyjson import to_json

from .style import Style

id_lock = Lock()


@on_delete_check(
    check=[
        ("fm.AlarmRule", "min_severity"),
        ("fm.AlarmRule", "max_severity"),
    ]
)
class AlarmSeverity(
    ModelIdMixin, DocumentByCodeMixin, DocumentByIdMixin, CollectionMixin, Document
):
    """
    Alarm severities
    """

    _model_id = "fm.AlarmSeverity"

    _code_cache_maxsize: ClassVar[int] = 50

    _id_cache_maxsize: ClassVar[int] = 50
    _id_cache_ttl: ClassVar[int] = 60

    meta = {
        "collection": "alarmseverities",
        "strict": False,
        "auto_create_index": False,
        "indexes": ["severity", "code"],
    }

    _json_collection = CollectionConfig(
        name="fm.alarmseverities",
        unique_fields=["name"],
    )

    name = StringField(required=True, unique=True)
    uuid = UUIDField(binary=True)
    description = StringField(required=False)
    severity = IntField(required=True)
    code = StringField(required=False)
    style: Style = ForeignKeyField(Style, required=True)
    # Minimal alarm weight to reach severity
    min_weight = IntField(required=False)
    sound = StringField(default="alarm")
    volume = IntField(default=100)

    _css_cache = cachetools.TTLCache(maxsize=1000, ttl=600)
    _order_cache = {}
    _weight_cache = {}

    def __str__(self) -> str:
        return self.name

    def __gt__(self, other) -> bool:
        return self.severity > other.severity

    def __ge__(self, other) -> bool:
        return self.severity >= other.severity

    def __eq__(self, other) -> bool:
        return self.severity == other.severity

    @classmethod
    def get_from_labels(cls, labels: list[str]) -> AlarmSeverity | None:
        """

        Args
            labels:

        """
        for ll in labels:
            if ll.startswith("noc::severity::"):
                return AlarmSeverity.get_by_code(ll[15:].upper())
        return None

    @classmethod
    @cachetools.cached(_order_cache, lock=id_lock)
    def get_ordered(cls) -> list[AlarmSeverity]:
        """
        Returns list of severities ordered in acvending order
        """
        return list(AlarmSeverity.objects.order_by("severity"))

    @classmethod
    @cachetools.cached(_weight_cache, lock=id_lock)
    def get_weights(cls) -> tuple[list[int], list[int], list[float]]:
        """
        Returns list of (weight, alpha)
        """
        sevs = cls.get_ordered()
        weights = [(s.min_weight or 0) for s in sevs]
        severities = [s.severity for s in sevs]
        dw = [float(w1 - w0) for w0, w1 in itertools.pairwise(weights)]
        ds = [float(s1 - s0) for s0, s1 in itertools.pairwise(severities)]
        alpha = [(s / w if w else 0) for s, w in zip(ds, dw)]
        alpha.append(alpha[-1])
        return severities, weights, alpha

    @classmethod
    def get_severity(cls, severity) -> AlarmSeverity | None:
        """
        Returns Alarm Severity instance corresponding to numeric value
        """
        for s in reversed(cls.get_ordered()):
            if severity >= s.severity:
                return s
        return s

    @classmethod
    @cachetools.cached(_css_cache, lock=id_lock)
    def get_severity_css_class_name(cls, severity):
        return cls.get_severity(severity).style.css_class_name

    def to_json(self) -> str:
        return to_json(
            {
                "name": self.name,
                "$collection": self._json_collection.name,
                "uuid": self.uuid,
                "description": self.description,
                "severity": self.severity,
                "min_weight": self.min_weight,
                "code": self.code,
                "style__name": self.style.name,
            },
            order=["name", "$collection", "uuid", "description", "severity", "style"],
        )

    @classmethod
    def severity_for_weight(cls, w) -> int:
        """
        Calculate absolute severity for given weight *w*
        Returns:
            severity as int
        """

        def find(weights, w):
            i = 0
            for i, mw in enumerate(weights):
                if w < mw:
                    return max(i - 1, 0)
            return i

        severities, weights, alpha = cls.get_weights()
        i = find(weights, w)
        return severities[i] + int(alpha[i] * (w - weights[i]))

    def get_css_class(self) -> str | None:
        return self.style.get_css_class() if self.style else None
