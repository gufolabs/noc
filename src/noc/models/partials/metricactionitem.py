# ---------------------------------------------------------------------
# MetricActionItem
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Any

# Third-party modules
from mongoengine.document import EmbeddedDocument
from mongoengine.fields import (
    BooleanField,
    DictField,
    EmbeddedDocumentListField,
)

# NOC modules
from noc.core.cdag.factory.config import GraphConfig, NodeItem
from noc.core.cdag.node.alarm import VarItem
from noc.core.mongo.fields import PlainReferenceField

from ..metricaction import MetricAction
from ..metrictype import MetricType
from ..pool import Pool
from .metricrule_thresholdconfig import ThresholdConfig


class MetricActionItem(EmbeddedDocument):
    is_active = BooleanField(default=True)
    metric_type: MetricType = PlainReferenceField(MetricType)
    metric_action: MetricAction = PlainReferenceField(MetricAction)
    metric_action_params: dict[str, Any] = DictField()
    thresholds = EmbeddedDocumentListField(ThresholdConfig)

    def __str__(self) -> str:
        if self.metric_action:
            return str(self.metric_action)
        if self.metric_type:
            return str(self.metric_type)
        return ""

    @property
    def action_id(self) -> str:
        if self.metric_action:
            return str(self.metric_action.id)
        if self.metric_type:
            return str(self.metric_type.id)

    def clean(self) -> None:
        ma_params = {}
        if not self.metric_action:
            self.metric_action_params = {}
            return
        for param in self.metric_action.params:
            if param.name not in self.metric_action_params:
                continue
            ma_params[param.name] = param.clean_value(self.metric_action_params[param.name])
        self.metric_action_params = ma_params

    def get_config(self, rule_id: str) -> GraphConfig:
        fm_pool = Pool.get_default_fm_pool()
        return GraphConfig(
            nodes=[
                NodeItem(
                    name="alarm",
                    type="threshold",
                    inputs=[{"name": "x", "node": self.metric_type.field_name}],
                    config={
                        "rule_id": str(rule_id),
                        "action_id": str(self.action_id),
                        "reference": "th:{{vars.rule}}:{{vars.threshold}}:{{object}}:"
                        "{{alarm_class}}:{{';'.join(labels)}}",
                        "error_text_template": None,
                        "thresholds": [t.get_config() for t in self.thresholds],
                        "pool": fm_pool.name if fm_pool else None,
                        "vars": [
                            VarItem(name="rule", value=str(rule_id)),
                            VarItem(name="metric", value=str(self.metric_type.name)),
                        ],
                    },
                )
            ]
        )
