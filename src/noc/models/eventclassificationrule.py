# ---------------------------------------------------------------------
# EventClassificationRule model
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Future imports

# Python modules
import re
from collections.abc import Iterable
from pathlib import Path
from typing import Any

# Third-party modules
from mongoengine.document import Document
from mongoengine.fields import (
    EmbeddedDocumentListField,
    EnumField,
    IntField,
    ListField,
    ReferenceField,
    StringField,
    UUIDField,
)

# NOC modules
from noc.config import config
from noc.core.change.decorator import change
from noc.core.collection.config import CollectionConfig
from noc.core.escape import fm_unescape
from noc.core.fm.event import Event, EventSource, MessageType, Target
from noc.core.model.mixins.by_id.document import DocumentByIdMixin
from noc.core.model.mixins.model_id.base import ModelIdMixin
from noc.core.mongo.fields import PlainReferenceField
from noc.core.path import safe_json_path
from noc.core.prettyjson import to_json
from noc.core.profile.loader import loader as profile_loader
from noc.models.partials.eventclassificationpattern import EventClassificationPattern  # noqa: F401
from noc.models.partials.eventclassificationrulelabel import EventClassificationRuleLabel  # noqa: F401
from noc.models.partials.eventclassificationrulevar import EventClassificationRuleVar  # noqa: F401
from noc.models.partials.eventclassificationtestcase import EventClassificationTestCase  # noqa: F401

from .eventclass import EventClass
from .mib import MIB
from .profile import GENERIC_PROFILE, Profile


@change
class EventClassificationRule(ModelIdMixin, DocumentByIdMixin, Document):
    """
    Classification rules
    """

    meta = {
        "collection": "eventclassificationrules",
        "strict": False,
        "auto_create_index": False,
    }
    _model_id = "fm.EventClassificationRule"

    _json_collection = CollectionConfig(
        name="fm.eventclassificationrules",
        depends_on=["fm.eventclasses"],
        unique_fields=["name"],
    )

    name = StringField(required=True, unique=True)
    uuid = UUIDField(binary=True)
    description = StringField(required=False)
    event_class: EventClass = PlainReferenceField(EventClass, required=True)
    preference = IntField(required=True, default=1000)
    patterns = EmbeddedDocumentListField(EventClassificationPattern)
    sources: list[EventSource] = ListField(
        EnumField(EventSource), default=lambda: [EventSource.OTHER]
    )
    profiles: list[Profile] = ListField(ReferenceField(Profile))
    message_rx: str = StringField()
    # datasources = EmbeddedDocumentListField(DataSource)
    vars = EmbeddedDocumentListField(EventClassificationRuleVar)
    labels = EmbeddedDocumentListField(EventClassificationRuleLabel)
    test_cases = EmbeddedDocumentListField(EventClassificationTestCase)

    def __str__(self):
        return self.name

    def iter_changed_datastream(self, changed_fields=None):
        if config.datastream.enable_cfgeventrules:
            yield "cfgeventrules", self.id

    @property
    def short_name(self):
        return self.name.split(" | ")[-1]

    @property
    def json_data(self) -> dict[str, Any]:
        r = {
            "name": self.name,
            "$collection": self._json_collection.name,
            "uuid": self.uuid,
            "event_class__name": self.event_class.name,
            "preference": self.preference,
            "sources": [s.value for s in self.sources],
            "patterns": [p.json_data for p in self.patterns],
            "labels": [ll.json_data for ll in self.labels],
        }
        if self.message_rx:
            r["message_rx"] = self.message_rx
        if self.profiles:
            r["profiles"] = [mt.name for mt in self.profiles]
        if self.description:
            r["description"] = self.description
        if self.vars:
            r["vars"] = [s.json_data for s in self.vars]
        if self.test_cases:
            r["test_cases"] = [t.json_data for t in self.test_cases]
        return r

    def to_json(self) -> str:
        return to_json(
            self.json_data,
            order=[
                "name",
                "$collection",
                "uuid",
                "description",
                "event_class__name",
                "preference",
                "sources",
                "vars",
                "patterns",
            ],
        )

    def get_json_path(self) -> Path:
        return safe_json_path(self.name)

    @staticmethod
    def resolve_vars(data: list[dict[str, Any]]) -> dict[str, Any]:
        r = {}
        snmp_vars = {}
        for d in data:
            if d.get("snmp_raw"):
                snmp_vars[d["name"]] = d["value"]
                r[d["name"]] = fm_unescape(d["value"]).decode(errors="ignore")
            else:
                r[d["name"]] = d["value"]
        if snmp_vars:
            r.update(MIB.resolve_vars(snmp_vars))
        return r

    def iter_cases(self) -> Iterable[tuple[Event, dict[str, Any]]]:
        ts = 0
        mt = MessageType(profile=GENERIC_PROFILE, source=self.sources[0])
        if self.profiles:
            mt.profile = self.profiles[0].name
        for p in self.patterns:
            if p.key_re in ("^source$", "source"):
                mt.source = EventSource(p.value_re.strip("^$"))
            if p.key_re in ("^profile$", "profile"):
                mt.profile = p.value_re.strip("^$").replace("\\", "")
        for tc in self.test_cases:
            yield (
                Event(
                    ts=ts + 1,
                    target=Target(address="10.10.10.10", name="test", id="10"),
                    data=[],
                    type=mt,
                    message=tc.message,
                    labels=tc.input_labels or None,
                ),
                self.resolve_vars(tc.raw_vars),
            )

    @classmethod
    def get_rule_config(cls, rule: EventClassificationRule):
        """Return MetricConfig for Metrics service"""
        rule_profiles = {p.name for p in rule.profiles}
        for x in rule.patterns:
            # Store profile
            if x.key_re.strip("^$") != "profile":
                continue
            rx = re.compile(x.value_re)
            profiles = list(profile_loader.iter_profiles())
            rule_profiles |= {p for p in profiles if rx.search(p)}
        return {
            "id": str(rule.id),
            "name": rule.name,
            "$type": "classification",
            "event_class": {
                "id": str(rule.event_class.id),
                "name": rule.event_class.name,
                "bi_id": str(rule.event_class.bi_id),
            },
            "sources": [s.value for s in rule.sources],
            "profiles": list(rule_profiles),
            "preference": rule.preference,
            "message_rx": rule.message_rx,
            "patterns": [{"key_re": p.key_re, "value_re": p.value_re} for p in rule.patterns],
            "vars": [{"name": v.name, "value": v.value} for v in rule.vars],
            "labels": [
                {
                    "wildcard": ll.wildcard,
                    "is_required": ll.is_required,
                    "set_var": ll.set_var or None,
                }
                for ll in rule.labels
            ],
            "to_drop": rule.event_class.to_drop,
            "to_dispose": rule.event_class.to_dispose,
        }
