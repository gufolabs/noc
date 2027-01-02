# ---------------------------------------------------------------------
# MetricAction model
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Future imports

# Python modules
from collections import defaultdict
from collections.abc import Iterator
from typing import Any

# Third-party modules
from bson import ObjectId
from mongoengine.document import Document
from mongoengine.errors import ValidationError
from mongoengine.fields import (
    EmbeddedDocumentField,
    EmbeddedDocumentListField,
    StringField,
    UUIDField,
)

# NOC modules
from noc.config import config
from noc.core.cdag.factory.config import GraphConfig, InputItem, NodeItem
from noc.core.cdag.node.alarm import VarItem
from noc.core.change.decorator import change
from noc.core.collection.config import CollectionConfig
from noc.core.expr import get_fn, get_vars
from noc.core.model.decorator import on_delete_check
from noc.core.model.mixins.by_id.document import DocumentByIdMixin
from noc.core.model.mixins.collection import CollectionMixin
from noc.core.model.mixins.model_id.base import ModelIdMixin
from noc.core.mongo.fields import PlainReferenceField
from noc.core.prettyjson import to_json

from .metrictype import MetricType
from .partials.activationconfig import ActivationConfig  # noqa: F401
from .partials.alarmconfig import AlarmConfig  # noqa: F401
from .partials.metricaction_inputmapping import InputMapping  # noqa: F401
from .partials.metricactionparam import MetricActionParam  # noqa: F401
from .types.metricaction_consts import TYPE_MAP  # noqa: F401


@change
@on_delete_check(check=[("pm.MetricRule", "actions.metric_action")])
class MetricAction(ModelIdMixin, DocumentByIdMixin, CollectionMixin, Document):
    meta = {
        "collection": "metricactions",
        "strict": False,
        "auto_create_index": False,
    }
    _model_id = "pm.MetricAction"

    _json_collection = CollectionConfig(
        name="pm.metricactions",
        unique_fields=["name"],
    )

    name = StringField(unique=True, required=True)
    uuid = UUIDField(binary=True)
    description = StringField()
    params = EmbeddedDocumentListField(MetricActionParam)
    compose_inputs = EmbeddedDocumentListField(InputMapping)
    compose_expression = StringField(default=None)
    compose_metric_type: MetricType = PlainReferenceField(MetricType)
    activation_config: ActivationConfig = EmbeddedDocumentField(ActivationConfig)
    deactivation_config: ActivationConfig = EmbeddedDocumentField(ActivationConfig)
    key_expression: str = StringField(default=None)
    alarm_config: AlarmConfig = EmbeddedDocumentField(AlarmConfig)

    def __str__(self) -> str:
        return self.name

    def clean(self) -> None:
        if not self.compose_inputs or not self.compose_inputs[0].metric_type:
            raise ValidationError({"compose_inputs": "Empty MetricType"})
        if not self.compose_expression:
            return

        # Same scope check
        scope = self.compose_inputs[0].metric_type.scope.table_name
        for ci in self.compose_inputs:
            if ci.metric_type.scope.table_name != scope:
                raise ValidationError(
                    {"compose_inputs": f"Metric {ci.metric_type.name} not in the scope {scope}"}
                )

        # Executable check
        try:
            get_fn(self.compose_expression)
        except SyntaxError as e:
            raise ValidationError({"compose_expression": f"Syntax error {e}"}) from e
        except AttributeError as e:
            raise ValidationError({"compose_expression": f"{e}"}) from e

        try:
            metric_fields = get_vars(self.compose_expression)
        except (SyntaxError, AttributeError) as e:
            raise ValidationError({"compose_expression": str(e)}) from e
        inputs = [mi.metric_type for mi in self.compose_inputs]
        for m_f in metric_fields:
            mt = MetricType.get_by_field_name(m_f, scope)
            if not mt or mt not in inputs:
                raise ValidationError(
                    {"compose_expression": f"Unknown variable {m_f} on expression"}
                )

    @property
    def json_data(self) -> dict[str, Any]:
        r = {
            "name": self.name,
            "$collection": self._json_collection.name,
            "uuid": self.uuid,
            "params": [p.json_data for p in self.params],
            "compose_inputs": [ci.json_data for ci in self.compose_inputs],
        }
        if self.description:
            r["description"] = self.description
        if self.compose_expression:
            r["compose_expression"] = self.compose_expression
        if self.activation_config and (
            self.activation_config.window_function or self.activation_config.activation_function
        ):
            r["activation_config"] = self.activation_config.json_data
        if self.deactivation_config and (
            self.deactivation_config.window_function or self.deactivation_config.activation_function
        ):
            r["deactivation_config"] = self.deactivation_config.json_data
        if self.key_expression:
            r["key_expression"] = self.key_expression
        if self.alarm_config:
            r["alarm_config"] = self.alarm_config.json_data
        return r

    def to_json(self) -> str:
        return to_json(
            self.json_data,
            order=["name", "$collection", "uuid", "description", "params", "compose_inputs"],
        )

    def get_config(
        self,
        prefix: str | None = None,
        enable_dump: bool = False,
        rule_id: str | None = None,
        thresholds: Any | None = None,
        **kwargs,
    ) -> GraphConfig | None:
        """
        Getting Graph config from MetricAction
        Args:
            prefix: NodeID prefix
            enable_dump: Include DumpNode to config
            rule_id: Set if apply action to rule
            thresholds: Thresholds params
        """
        # Configs
        node_configs = defaultdict(dict)
        for p in self.params:
            if not p.name:
                continue
            value = kwargs.get(p.name, p.default)
            if not value:
                continue
            node, config_name = p.name.split(".")
            try:
                value = p.clean_value(value)
            except ValueError:
                # Bad value for param
                continue
            node_configs[node][config_name] = value
        # Inputs Probe node
        inputs: list[InputItem] = []  # External Probe Inputs
        nodes: dict[str, NodeItem] = {}
        prefix: str = f"{prefix}-" if prefix else ""
        for num, ci in enumerate(self.compose_inputs):
            inputs.append(InputItem(name=ci.metric_type.field_name, node=ci.metric_type.field_name))  # ty: ignore[invalid-argument-type]
        # Probe nodes
        if self.compose_expression:
            ci = []
            for ii in inputs:
                ci.append(InputItem(name=ii.name, node=ii.node, dynamic=True))
            nodes["compose"] = NodeItem(
                name=f"{prefix}compose",
                type="composeprobe",
                description="",
                config={"expression": self.compose_expression, "unit": "1"},
                inputs=ci,
            )
            g_input = InputItem(name="x", node=f"{prefix}compose")
        else:
            # If function is not set - only first input used
            g_input = InputItem(name="x", node=inputs[0].node)
        key_input = None
        # Activation
        if self.activation_config and self.activation_config.window_function:
            config = {
                "min_window": self.activation_config.min_window,
                "max_window": self.activation_config.max_window,
                "type": self.activation_config.window_type[0],
            }
            config.update(self.activation_config.window_config)
            nodes["activation-window"] = NodeItem(
                name=f"{prefix}activation-window",
                type=self.activation_config.window_function,
                config=config,
                inputs=[InputItem(name="x", node=g_input.node)],
            )
            key_input = InputItem(name="x", node=f"{prefix}activation-window")
        if self.activation_config and self.activation_config.activation_function:
            nodes["activation-function"] = NodeItem(
                name=f"{prefix}activation-function",
                type=self.activation_config.activation_function,
                config=self.activation_config.activation_config,
                inputs=[key_input or g_input],
            )
            key_input = InputItem(name="x", node=f"{prefix}activation-function")
        dkey_input = None
        # Deactivation
        if self.deactivation_config and self.deactivation_config.window_function:
            config = {
                "min_window": self.deactivation_config.min_window,
                "max_window": self.deactivation_config.max_window,
                "type": self.deactivation_config.window_type[0],
            }
            config.update(self.deactivation_config.window_config)
            nodes["deactivation-window"] = NodeItem(
                name=f"{prefix}deactivation-window",
                type=self.deactivation_config.window_function,
                config=config,
                inputs=[InputItem(name="x", node=g_input.node)],
            )
            dkey_input = InputItem(name="deactivate_x", node=f"{prefix}deactivation-window")
        if self.deactivation_config and self.deactivation_config.activation_function:
            nodes["deactivation-function"] = NodeItem(
                name=f"{prefix}deactivation-function",
                type=self.deactivation_config.activation_function,
                config=self.deactivation_config.activation_config,
                inputs=(
                    [g_input]
                    if not dkey_input
                    else [InputItem(name="x", node=f"{prefix}deactivation-window")]
                ),
            )
            dkey_input = InputItem(name="deactivate_x", node=f"{prefix}deactivation-function")
        # Key function
        if self.key_expression:
            kc_inputs = get_vars(self.key_expression)
            ci = []
            for ii in inputs:
                if ii.name not in kc_inputs:
                    continue
                ci.append(InputItem(name=ii.name, node=ii.node, dynamic=True))
            if ci:
                nodes["keycompose"] = NodeItem(
                    name=f"{prefix}keycompose",
                    type="composeprobe",
                    description="",
                    config={"expression": self.key_expression, "unit": "1"},
                    inputs=ci,
                )
                nodes["key"] = NodeItem(
                    name=f"{prefix}key",
                    type="key",
                    inputs=[
                        InputItem(name="key", node=f"{prefix}keycompose"),
                        key_input or g_input,
                    ],
                )
                key_input = InputItem(name="x", node=f"{prefix}key")
        if self.compose_metric_type:
            nodes["compose_{self.compose_metric_type.field_name}"] = NodeItem(
                name=f"{prefix}compose_{self.compose_metric_type.field_name}",
                type="probe",
                config={"units": "1"},
                inputs=[key_input or g_input],
            )
        # Alarm
        if self.alarm_config and self.alarm_config.alarm_class:
            nodes["alarm"] = NodeItem(
                name=f"{prefix}alarm",
                type="threshold" if thresholds else "alarm",
                inputs=[key_input or g_input],
                config={
                    "rule_id": str(rule_id),
                    "action_id": str(self.id),
                    "alarm_class": self.alarm_config.alarm_class.name,
                    "reference": self.alarm_config.reference
                    or "th:{{vars.rule}}:{{vars.action}}:{{object}}:{{alarm_class}}:{{';'.join(labels)}}",
                    "error_text_template": self.alarm_config.error_text_template,
                    "vars": [
                        VarItem(name="rule", value=str(rule_id)),
                        VarItem(name="action", value=str(self.id)),
                        VarItem(name="metric", value=str(self.compose_inputs[0].metric_type.name)),
                    ],
                },
            )
            if thresholds:
                nodes["alarm"].config["thresholds"] = thresholds
            if dkey_input:
                if nodes["alarm"].inputs is None:
                    nodes["alarm"].inputs = []
                nodes["alarm"].inputs.append(
                    InputItem(name=dkey_input.name, node=dkey_input.node, dynamic=True)
                )
        # Apply param to Node config
        for node_id in node_configs:
            if node_id in nodes:
                node = nodes[node_id]
                if node.config is None:
                    node.config = {}
                node.config.update(node_configs[node_id])
        if enable_dump:
            nodes["dump"] = NodeItem(
                name=f"{prefix}dump",
                type="dump",
                inputs=[*inputs[:], key_input or g_input],
            )
            if dkey_input:
                if nodes["dump"].inputs is None:
                    nodes["dump"].inputs = []
                nodes["dump"].inputs.append(dkey_input)
        if not nodes:
            return None
        return GraphConfig(nodes=list(nodes.values()))

    def iter_changed_datastream(self, changed_fields=None) -> Iterator[tuple[str, ObjectId | None]]:
        from .metricrule import MetricRule

        if config.datastream.enable_cfgmetricrules:
            for rid in MetricRule.objects.filter(actions__metric_action=self.id):
                yield "cfgmetricrules", rid.id
