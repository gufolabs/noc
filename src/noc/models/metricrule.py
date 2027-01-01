# ---------------------------------------------------------------------
# MetricRule model
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Future imports

# Python modules
from collections import defaultdict
from collections.abc import Callable, Iterable, Iterator
from threading import Lock
from typing import Any

# Third-party modules
import cachetools
from bson import ObjectId
from django.db.models.query_utils import Q as d_q
from mongoengine.document import Document
from mongoengine.fields import (
    BooleanField,
    EmbeddedDocumentListField,
    StringField,
)
from mongoengine.queryset.visitor import Q as m_q

# NOC modules
from noc.config import config
from noc.core.change.decorator import change
from noc.core.matcher import build_matcher
from noc.core.model.mixins.by_id.document import DocumentByIdMixin
from noc.core.model.mixins.model_id.base import ModelIdMixin

from .partials.metricactionitem import MetricActionItem  # noqa: F401
from .partials.metricrule_match import Match  # noqa: F401
from .partials.metricrule_thresholdconfig import ThresholdConfig  # noqa: F401

rule_lock = Lock()
rules_lock = Lock()


@change
class MetricRule(ModelIdMixin, DocumentByIdMixin, Document):
    meta = {
        "collection": "metricrules",
        "strict": False,
        "auto_create_index": False,
    }
    _model_id = "pm.MetricRule"
    name = StringField(unique=True, required=True)
    description = StringField()
    is_active = BooleanField(default=True)
    match = EmbeddedDocumentListField(Match)
    actions = EmbeddedDocumentListField(MetricActionItem)

    _rule_cache = cachetools.TTLCache(100, ttl=30)
    _rules_cache = cachetools.TTLCache(10, ttl=60)

    def __str__(self) -> str:
        return self.name

    @classmethod
    @cachetools.cached(_rule_cache, lock=rule_lock)
    def get_rules_matcher(
        cls,
    ) -> tuple[tuple[tuple[str, str], frozenset[str | None], Callable | None], ...]:
        """Build matcher based on Profile Match Rules"""
        r: dict[tuple[str, str], tuple[frozenset[str | None], Callable | None]] = {}
        for rule in MetricRule.objects.filter(is_active=True):
            for a in rule.actions:
                if not a.is_active:
                    continue
                r[str(rule.id), str(a.action_id)] = (
                    frozenset(rule.get_scopes()),
                    rule.get_matcher(),
                )
        return tuple((x, r[x][0], r[x][1]) for x in r)

    def iter_conditions(self) -> Iterable[Match]:
        """"""
        for match in self.match or []:
            if not match.labels and not match.exclude_labels:
                continue
            yield match

    def get_matcher(self) -> Callable | None:
        """Build matcher structure"""
        expr = [mr.get_match_expr() for mr in self.iter_conditions()]
        if not expr:
            return None
        if len(expr) == 1:
            return build_matcher(expr[0])
        return build_matcher({"$or": expr})

    def get_scopes(self) -> set[str | None]:
        """Return used scopes on actions"""
        scopes: set[str | None] = set()
        for a in self.actions:
            if not a.metric_type and not a.metric_action:
                continue
            if a.metric_type:
                scopes.add(a.metric_type.scope.table_name)
                continue
            for ci in a.metric_action.compose_inputs:
                scopes.add(ci.metric_type.scope.table_name)
        return scopes

    def iter_changed_datastream(
        self, changed_fields=None
    ) -> Iterator[tuple[str, ObjectId | str | None]]:
        from .cpe import CPE
        from .interface import Interface
        from .managedobject import ManagedObject
        from .sensor import Sensor
        from .slaprobe import SLAProbe

        if config.datastream.enable_cfgmetricrules:
            yield "cfgmetricrules", self.id
        if not config.datastream.enable_cfgmetricstarget:
            return
        object_ids = set()
        # components
        mq = m_q()
        dq = d_q()
        scopes = self.get_scopes()
        for match in self.match:
            if match.resource_groups:
                ids = ManagedObject.objects.filter(
                    effective_service_groups__contains=[str(g) for g in match.resource_groups],
                ).values_list("id", flat=True)
                if not ids:
                    continue
                q = m_q(effective_labels__all=list(match.labels), managed_object__in=ids)
            else:
                q = m_q(effective_labels__all=list(match.labels), managed_object__exists=True)
            if "interface" in scopes:
                object_ids |= set(Interface.objects.filter(q).distinct(field="managed_object"))
            if "sensor" in scopes:
                object_ids |= set(Sensor.objects.filter(q).distinct(field="managed_object"))
            dq |= match.get_model_q()
            mq |= match.get_q()

        if "sla" in scopes:
            for bi_id in SLAProbe.objects.filter(mq).distinct(field="bi_id"):
                yield "cfgmetricstarget", f"sla.SLAProbe::{bi_id}"
        scopes -= {"interface", "sensor", "sla"}
        if object_ids:
            dq |= d_q(id__in=list(object_ids))
        if scopes or dq:
            for bi_id in ManagedObject.objects.filter(dq).values_list("bi_id", flat=True):
                yield "cfgmetricstarget", f"sa.ManagedObject::{bi_id}"
        if scopes and mq:
            for bi_id in CPE.objects.filter(mq).distinct(field="bi_id"):
                yield "cfgmetricstarget", f"inv.CPE::{bi_id}"

    @classmethod
    def get_affected_rules(
        cls, ctx: dict[str, Any], scope: str | None = None
    ) -> list[tuple[str, str]]:
        """Getting rules for ctx"""
        r: list[tuple[str, str]] = []
        for rule_id, scopes, matcher in cls.get_rules_matcher():
            if scope and scope not in scopes:
                continue
            if not matcher:
                continue
            if matcher(ctx):
                r.append(rule_id)
        return r

    @classmethod
    @cachetools.cached(_rules_cache, lock=rules_lock)
    def get_rules(cls) -> dict[set[str], list[MetricActionItem]]:
        r = defaultdict(list)
        for rid, match, actions in MetricRule.objects.filter(is_active=True).scalar(
            "id", "match", "actions"
        ):
            for m in match:
                for a in actions:
                    if not a.is_active:
                        continue
                    r[frozenset(m.labels)].append([rid, a])
        return r

    @classmethod
    def iter_rules_actions(cls, labels) -> Iterable[tuple[str, str]]:
        """Iter Rules for labels"""
        labels = set(labels)
        rules = cls.get_rules()
        for rlabels, actions in rules.items():
            if rlabels - labels:
                continue
            for rid, a in actions:
                if a.metric_action:
                    yield str(rid), str(a.metric_action.id)
                elif a.metric_type:
                    yield str(rid), str(a.metric_type.id)

    @classmethod
    def get_config(cls, rule: MetricRule) -> dict[str, Any]:
        """Datastream rule config"""
        actions = []
        for num, action in enumerate(rule.actions):
            if not action.is_active:
                continue
            if action.metric_type and action.thresholds:
                a_config = action.get_config(rule_id=rule.id)
                actions.append(
                    {
                        "id": str(action.metric_type.id or 0),
                        "name": str(f"Threshold_{action.metric_type.name}"),
                        "graph_config": a_config.model_dump(),
                        "inputs": [
                            {
                                "input_name": "in",
                                "probe_id": action.metric_type.field_name,
                                "sender_id": action.metric_type.scope.table_name,
                            }
                        ],
                    }
                )
                continue
            if not action.metric_action:
                continue
            a_config = action.metric_action.get_config(
                **action.metric_action_params,
                rule_id=rule.id,
                thresholds=[t.get_config() for t in action.thresholds],
            )
            if not a_config:
                continue
            r_action = {
                "id": str(action.metric_action.id),
                "name": str(action.metric_action),
                "graph_config": a_config.model_dump(),
                "inputs": [input.config for input in action.metric_action.compose_inputs],
            }
            actions.append(r_action)
        return {
            "id": str(rule.id),
            "name": rule.name,
            "actions": actions,
            "match": [
                {"labels": m.labels or [], "exclude_labels": m.exclude_labels or []}
                for m in rule.iter_conditions()
            ],
        }
