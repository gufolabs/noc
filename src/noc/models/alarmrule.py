# ---------------------------------------------------------------------
# AlarmRule model
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Future imports

# Python modules
from collections.abc import Callable
from typing import Any

# Third-party modules
from mongoengine.document import Document
from mongoengine.fields import (
    BooleanField,
    EmbeddedDocumentListField,
    IntField,
    ReferenceField,
    StringField,
)

# NOC modules
from noc.core.change.decorator import change
from noc.core.matcher import build_matcher
from noc.core.model.mixins.bi.document import DocumentBiSyncMixin
from noc.core.model.mixins.by_id.document import DocumentByIdMixin
from noc.core.model.mixins.by_name.document import DocumentByNameMixin
from noc.core.model.mixins.model_id.base import ModelIdMixin
from noc.core.mongo.fields import PlainReferenceField
from noc.models.partials.action import Action  # noqa: F401
from noc.models.partials.alarmrule_match import Match  # noqa: F401
from noc.models.partials.group import Group  # noqa: F401

from .alarmclass import AlarmClass
from .alarmseverity import AlarmSeverity
from .escalationprofile import EscalationProfile


@change
class AlarmRule(
    ModelIdMixin, DocumentByNameMixin, DocumentByIdMixin, DocumentBiSyncMixin, Document
):
    meta = {
        "collection": "alarmrules",
        "strict": False,
        "auto_create_index": False,
        "indexes": ["match.labels", ("match.alarm_class", "match.labels")],
    }
    _model_id = "fm.AlarmRule"

    name = StringField(unique=True, required=True)
    description = StringField()
    is_active = BooleanField(default=True)
    match = EmbeddedDocumentListField(Match)
    groups = EmbeddedDocumentListField(Group)
    actions = EmbeddedDocumentListField(Action)
    escalation_profile: EscalationProfile | None = ReferenceField(EscalationProfile)
    severity_policy = StringField(
        choices=[
            ("B", "Base"),
            ("AB", "Affected Based Severity Preferred"),
            ("AL", "Affected Limit"),
            ("ST", "By Tokens"),
        ],
        default="AL",
    )
    min_severity: AlarmSeverity | None = ReferenceField(AlarmSeverity, required=False)
    max_severity: AlarmSeverity | None = ReferenceField(AlarmSeverity, required=False)
    # Set, Match, Increase, Severity
    # severity_policy = StringField(
    #     choices=["match", "set", "inc", "dec"], default="set"
    # )
    rule_action = StringField(
        choices=[
            ("continue", "Continue processed"),
            ("drop", "Drop Alarm"),
            ("rewrite", "Rewrite Alarm Class"),
        ],
        default="continue",
    )
    rule_apply_delay = IntField(min_value=0, default=0)
    ttl_policy = StringField(
        choices=[
            ("D", "Disable"),
            ("C", "After Create"),
            ("U", "After Update"),
        ],
        default="D",
    )
    clear_after_delay = IntField(min_value=0, default=0)
    # checks
    alarm_class = PlainReferenceField(AlarmClass, required=False)
    stop_processing = BooleanField(default=False)

    DEFAULT_AC_NAME = "Group"

    def __str__(self):
        return self.name

    def get_matcher(self) -> Callable:
        """"""
        expr = [r.get_match_expr() for r in self.match]
        if len(expr) == 1:
            return build_matcher(expr[0])
        return build_matcher({"$or": expr})

    def is_match(self, alarm) -> bool:
        """Local Match rules"""
        matcher = self.get_matcher()
        ctx = alarm.get_matcher_ctx()
        return matcher(ctx)

    @classmethod
    def get_by_alarm(cls, alarm) -> list[AlarmRule]:
        return [ar for ar in AlarmRule.objects.filter(is_active=True) if ar.is_match(alarm)]

    @classmethod
    def get_config(cls, rule: AlarmRule):
        """Generate Rule config"""
        r: dict[str, Any] = {
            "id": str(rule.id),
            "name": rule.name,
            "is_active": rule.is_active,
            "actions": [],
            "groups": [g.get_config() for g in rule.groups],
            "match_expr": [r.get_match_expr() for r in rule.match],
            "rule_action": rule.rule_action,
            "severity_policy": rule.severity_policy,
            "stop_processing": rule.stop_processing,
        }
        for a in rule.actions:
            r["actions"] += [cfg.model_dump() for cfg in a.get_config()]
        if rule.rule_action == "rewrite" and rule.alarm_class:
            r["rewrite_alarm_class"] = str(rule.alarm_class.id)
        elif rule.rule_action == "rewrite" and not rule.alarm_class:
            r["rule_action"] = "continue"
        if rule.min_severity:
            r["min_severity"] = rule.min_severity.severity
        if rule.escalation_profile:
            r["escalation_profile"] = str(rule.escalation_profile.id)
            r["escalation_delay"] = rule.escalation_profile.get_delay()
            r["job"] = EscalationProfile.get_config(rule.escalation_profile)
        if rule.max_severity:
            r["max_severity"] = rule.max_severity.severity
        if rule.rule_apply_delay:
            r["rule_apply_delay"] = rule.rule_apply_delay
        if rule.ttl_policy != "D" and rule.clear_after_delay:
            r |= {"ttl_policy": rule.ttl_policy, "clear_after_delay": rule.clear_after_delay}
        return r
