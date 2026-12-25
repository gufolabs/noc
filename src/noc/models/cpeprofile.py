# ----------------------------------------------------------------------
# CPE Profile model
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Future imports

# Python modules
from collections import defaultdict
from collections.abc import Callable, Iterator
from functools import partial
from threading import Lock, RLock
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
from pymongo import ReadPreference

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

from .glyph import Glyph
from .managedobjectprofile import ManagedObjectProfile
from .partials.cpeprofile_matchrule import MatchRule  # noqa: F401
from .partials.cpeprofilemetrics import CPEProfileMetrics  # noqa: F401
from .pool import Pool
from .style import Style
from .types.cpeprofile_consts import CPE_TYPES  # noqa: F401
from .types.cpeprofile_metricconfig import MetricConfig  # noqa: F401
from .workflow import Workflow

id_lock = Lock()
ips_lock = RLock()
rule_lock = Lock()


@change
@on_delete_check(check=[("inv.CPE", "profile")])
class CPEProfile(ModelIdMixin, DocumentByIdMixin, DocumentBiSyncMixin, Document, LabelMixin):
    meta = {
        "collection": "cpeprofiles",
        "strict": False,
        "auto_create_index": False,
        "indexes": [
            "labels",
            "match_rules.labels",
            ("dynamic_classification_policy", "match_rules.labels"),
        ],
    }
    _model_id = "inv.CPEProfile"
    enable_setting: ClassVar[str | None] = "enable_cpeprofile"

    name = StringField(unique=True, required=True)
    description = StringField()
    workflow: Workflow | None = PlainReferenceField(
        Workflow, default=partial(Workflow.get_default_workflow, "inv.CPE")
    )
    style: Style | None = ForeignKeyField(Style)
    # Stencils
    glyph: Glyph | None = PlainReferenceField(Glyph, required=False, null=True)
    shape_title_template = StringField(max_length=256, required=False, null=True)
    # Sync CPE with Inventory Object
    sync_asset = BooleanField(default=False)
    # Sync CPE with ManagedObject
    sync_managedobject = BooleanField(default=False)
    object_profile: ManagedObjectProfile | None = ForeignKeyField(
        ManagedObjectProfile, required=False
    )
    object_pool: Pool | None = PlainReferenceField(Pool, required=False)
    # Sync CPE status
    cpe_status_discovery = StringField(choices=[("E", "Enable"), ("D", "Disable")], default="E")
    # Metrics
    metrics_default_interval = IntField(default=0, min_value=0)
    # Number interval buckets
    metrics_interval_buckets = IntField(default=1, min_value=0)
    # Interface profile metrics
    metrics = EmbeddedDocumentListField(CPEProfileMetrics)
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
    _status_discovery_cache = cachetools.TTLCache(maxsize=10, ttl=120)
    _cpe_profile_rules = cachetools.TTLCache(maxsize=10, ttl=300)

    DEFAULT_PROFILE_NAME = "default"
    DEFAULT_WORKFLOW_NAME = "Sensor Default"

    def __str__(self) -> str:
        return self.name

    @classmethod
    @cachetools.cached(_default_cache, lock=id_lock)
    def get_default_profile(cls) -> Self:
        sp = CPEProfile.objects.filter(name=cls.DEFAULT_PROFILE_NAME).first()
        if not sp:
            sp = cls(
                name=cls.DEFAULT_PROFILE_NAME,
                workflow=Workflow.objects.filter(name=cls.DEFAULT_WORKFLOW_NAME).first(),
            )
            sp.save()
        return cast("Self", sp)

    @classmethod
    @cachetools.cached(_status_discovery_cache, lock=ips_lock)
    def get_with_status_discovery(cls):
        """
        Get list of interface profile ids with status_discovery = True
        """
        return [
            x["_id"]
            for x in CPEProfile._get_collection()
            .with_options(read_preference=ReadPreference.SECONDARY_PREFERRED)
            .find({"cpe_status_discovery": {"$ne": "D"}}, {"_id": 1})
        ]

    @classmethod
    def _reset_caches(cls, id) -> None:
        cls.invalidate_id_cache(id)

    def iter_changed_datastream(self, changed_fields=None) -> Iterator[tuple[str, str]]:
        from .cpe import CPE

        if not config.datastream.enable_cfgmetricstarget:
            return
        if (
            changed_fields
            and "metrics_default_interval" not in changed_fields
            and "metrics" not in changed_fields
            and "labels" not in changed_fields
        ):
            return
        mos = set()
        for controllers, bi_id in CPE.objects.filter(profile=self).scalar("controllers", "bi_id"):
            if controllers and (not changed_fields or "metrics_default_interval" in changed_fields):
                # Check Active?
                mos.add(controllers[0].managed_object.bi_id)
            if not changed_fields or "metrics" in changed_fields or "labels" in changed_fields:
                yield "cfgmetricstarget", f"inv.CPE::{bi_id}"
        for bi_id in mos:
            yield "cfgmetricstarget", f"sa.ManagedObject::{bi_id}"

    def on_save(self) -> None:
        self._reset_caches(self.id)

    def get_metric_discovery_interval(self) -> int:
        r = [m.interval or self.metrics_default_interval for m in self.metrics]
        return min(r) if r else 0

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
    @cachetools.cached(_cpe_profile_rules, key=lambda x: "ruleset", lock=rule_lock)
    def get_profiles_matcher(cls) -> tuple[tuple[str, tuple[Callable, ...]], ...]:
        """Build matcher based on Profile Match Rules"""
        r = defaultdict(list)
        for mop_id, rules in CPEProfile.objects.filter(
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
