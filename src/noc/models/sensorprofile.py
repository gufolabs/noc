# ----------------------------------------------------------------------
# SensorProfile model
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Future imports

# Python modules
import operator
from collections import defaultdict
from collections.abc import Callable, Iterator
from functools import partial
from threading import Lock
from typing import ClassVar, Self, cast

# Third-party modules
import cachetools
from mongoengine.document import Document
from mongoengine.fields import (
    BooleanField,
    EmbeddedDocumentListField,
    IntField,
    ListField,
    StringField,
)
from mongoengine.queryset.visitor import Q as m_q

# NOC modules
from noc.config import config
from noc.core.change.decorator import change
from noc.core.change.model import ChangeField
from noc.core.matcher import build_matcher
from noc.core.model.decorator import on_delete_check
from noc.core.model.mixins.bi.document import DocumentBiSyncMixin
from noc.core.model.mixins.by_id.document import DocumentByIdMixin
from noc.core.model.mixins.label import LabelMixin
from noc.core.model.mixins.model_id.base import ModelIdMixin
from noc.core.mongo.fields import ForeignKeyField, PlainReferenceField

from .measurementunits import MeasurementUnits
from .metrictype import MetricType
from .partials.sensorprofile_matchrule import MatchRule  # noqa: F401
from .style import Style
from .workflow import Workflow

id_lock = Lock()
rule_lock = Lock()
matcher_lock = Lock()


@change
@on_delete_check(check=[("inv.Sensor", "profile")])
class SensorProfile(ModelIdMixin, DocumentByIdMixin, DocumentBiSyncMixin, Document, LabelMixin):
    meta = {
        "collection": "sensorprofiles",
        "strict": False,
        "auto_create_index": False,
        "indexes": [
            "labels",
            "match_rules.labels",
            ("dynamic_classification_policy", "match_rules.labels"),
        ],
    }
    _model_id = "inv.SensorProfile"
    enable_setting: ClassVar[str | None] = "enable_sensorprofile"

    name = StringField(unique=True, required=True)
    description = StringField()
    workflow: Workflow = PlainReferenceField(
        Workflow, default=partial(Workflow.get_default_workflow, "inv.Sensor")
    )
    style: Style | None = ForeignKeyField(Style)
    enable_collect = BooleanField(default=False)
    collect_interval = IntField(default=60)
    # PM Integration
    units: MeasurementUnits | None = PlainReferenceField(MeasurementUnits)
    metric_type: MetricType | None = PlainReferenceField(MetricType)
    mx_policy = StringField(
        choices=[("D", "Disable"), ("L", "Sensor Label"), ("A", "By Alias")], defaul="D"
    )
    alias_template = StringField()
    wiping_ttl = IntField(min_value=0, default=0)
    # Dynamic Profile Classification
    dynamic_classification_policy = StringField(
        choices=[("R", "By Rule"), ("D", "Disable")],
        default="R",
    )
    match_rules = EmbeddedDocumentListField(MatchRule)
    # Labels
    labels = ListField(StringField())
    effective_labels = ListField(StringField())

    _default_cache = cachetools.TTLCache(maxsize=100, ttl=60)
    _sensor_profile_matcher = cachetools.TTLCache(maxsize=100, ttl=300)
    _sensor_profile_rules = cachetools.TTLCache(maxsize=10, ttl=300)

    DEFAULT_PROFILE_NAME = "default"
    DEFAULT_WORKFLOW_NAME = "Sensor Default"

    def __str__(self) -> str:
        return self.name

    @classmethod
    @cachetools.cached(_default_cache, lock=id_lock)
    def get_default_profile(cls) -> Self:
        sp = SensorProfile.objects.filter(name=cls.DEFAULT_PROFILE_NAME).first()
        if not sp:
            sp = cls(
                name=cls.DEFAULT_PROFILE_NAME,
                workflow=Workflow.objects.filter(name=cls.DEFAULT_WORKFLOW_NAME).first(),
            )
            sp.save()
        return cast("Self", sp)

    def iter_changed_datastream(self, changed_fields=None) -> Iterator[tuple[str, str]]:
        from .sensor import Sensor

        if not config.datastream.enable_cfgmetricstarget:
            return
        if (
            changed_fields
            and "enable_collect" not in changed_fields
            and "units" not in changed_fields
        ):
            return
        mos = {
            mo.bi_id
            for mo in Sensor.objects.filter(profile=self, managed_object__exists=True).scalar(
                "managed_object"
            )
        }
        for bi_id in mos:
            yield "cfgmetricstarget", f"sa.ManagedObject::{bi_id}"

    @cachetools.cachedmethod(
        operator.attrgetter("_sensor_profile_matcher"),
        lock=lambda _: matcher_lock,
        key=operator.attrgetter("id"),
    )
    def get_matcher(self) -> Callable:
        """"""
        expr = [mr.get_match_expr() for mr in self.match_rules]
        if len(expr) == 1:
            return build_matcher(expr[0])
        return build_matcher({"$or": expr})

    def is_match(self, o) -> bool:
        """Local Match rules"""
        matcher = self.get_matcher()
        ctx = o.get_matcher_ctx()
        return matcher(ctx)

    @classmethod
    @cachetools.cached(_sensor_profile_rules, key=lambda x: "ruleset", lock=rule_lock)
    def get_profiles_matcher(cls) -> tuple[tuple[str, tuple[Callable, ...]], ...]:
        """Build matcher based on Profile Match Rules"""
        r = defaultdict(list)
        for mop_id, rules in SensorProfile.objects.filter(
            dynamic_classification_policy="R",
        ).values_list("id", "match_rules"):
            for mr in rules:
                r[(str(mop_id), mr.dynamic_order)].append(build_matcher(mr.get_match_expr()))
        return tuple((x[0], tuple(r[x])) for x in sorted(r, key=lambda i: i[1]))

    @classmethod
    def get_effective_profile(cls, o) -> str | None:
        policy = getattr(o, "get_dynamic_classification_policy", None)
        if policy and policy() == "D":
            # Dynamic classification not enabled
            return None
        ctx = o.get_matcher_ctx()
        for profile_id, matches in cls.get_profiles_matcher():
            for match in matches:
                if match(ctx):
                    return profile_id
        return None

    def get_instance_affected_query(
        self,
        changes: list[ChangeField] | None = None,
        include_match: bool = False,
    ) -> m_q:
        """Return queryset for instance"""
        q = m_q(profile=self.id)
        if include_match and self.match_rules:
            for mr in self.match_rules:
                q |= mr.get_q()
        return q

    def get_css_class(self) -> str | None:
        return self.style.get_css_class() if self.style else None
