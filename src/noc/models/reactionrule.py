# ---------------------------------------------------------------------
# Object Event Reaction Rule model
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Future imports

# Python modules
import logging
import operator
from collections.abc import Callable, Iterable
from threading import Lock
from typing import Any

# Third-party modules
# from pathlib import Path
import cachetools
from mongoengine.document import Document
from mongoengine.fields import (
    BooleanField,
    EmbeddedDocumentListField,
    IntField,
    ListField,
    ReferenceField,
    StringField,
    UUIDField,
)

# NOC modules
from noc.core.change.decorator import change
from noc.core.change.model import ChangeItem
from noc.core.change.policy import REACTION_MODELS
from noc.core.collection.config import CollectionConfig
from noc.core.matcher import build_matcher
from noc.core.model.decorator import on_delete_check, tree
from noc.core.model.mixins.bi.document import DocumentBiSyncMixin
from noc.core.model.mixins.by_id.document import DocumentByIdMixin
from noc.core.model.mixins.by_name.document import DocumentByNameMixin
from noc.core.model.mixins.model_id.base import ModelIdMixin
from noc.core.models.cfgactions import ActionType
from noc.core.mongo.fields import ForeignKeyField
from noc.core.runner.job import JobRequest

from . import get_model
from .notificationgroup import NotificationGroup
from .partials.actionitem import ActionItem  # noqa: F401
from .partials.affectedrule import AffectedRule  # noqa: F401
from .partials.fielddata import FieldData  # noqa: F401
from .partials.reactionrule_match import Match  # noqa: F401

rule_lock = Lock()
matcher_lock = Lock()

react_logger = logging.getLogger(__name__)


# Handler for manupulate ctx/Transmute ctx
#


@tree(field="replace_rule")
@on_delete_check(check=[("sa.ReactionRule", "replace_rule")])
@change
class ReactionRule(
    ModelIdMixin, DocumentByNameMixin, DocumentByIdMixin, DocumentBiSyncMixin, Document
):
    meta = {
        "collection": "reactionrules",
        "strict": False,
        "auto_create_index": False,
        "indexes": [("is_active", "object_model", "conditions")],
    }
    _model_id = "sa.ReactionRule"

    _json_collection = CollectionConfig(
        name="sa.eventreactionrules",
        depends_on=["inv.capabilities", "fm.alarmclasses"],
        unique_fields=["name"],
    )

    name = StringField(unique=True, required=True)
    description = StringField()
    uuid = UUIDField(binary=True)
    is_active = BooleanField(default=True)
    preference = IntField(required=True, default=1000)
    # Replace Rule
    replace_rule_policy = StringField(
        required=True,
        choices=[
            ("D", "Disable"),
            ("w", "Whole"),
            ("c", "Extend Condition"),
            ("a", "Action"),
        ],
        default="a",
    )
    replace_rule: ReactionRule | None = ReferenceField("self", required=False)
    # Conditions
    # Register from Model
    object_model = StringField(
        choices=list(REACTION_MODELS),
        required=True,
    )
    conditions = EmbeddedDocumentListField(Match)
    execute_policy = StringField(
        choices=[
            ("J", "As Job"),
            ("A", "Job with Approve"),
            ("R", "Immediate"),
        ],
        default="R",
    )
    stop_processing = BooleanField(default=False)
    # Match Handler -> ChangedItem ->
    operations: list[str] = ListField(
        StringField(
            choices=[
                "create",
                "update",
                "delete",
                "topology",
                "config",
                "config_changed",
                "version_changed",
                "version_set",
                "any",
            ],
            default="any",
        ),
    )
    # Context
    field_data = EmbeddedDocumentListField(FieldData)
    affected_rules = EmbeddedDocumentListField(AffectedRule)
    # Controller, Scenario
    # Action Commands Set
    # action_command_set= EmbeddedDocumentListField(ActionCommands)
    # Actions
    actions = EmbeddedDocumentListField(ActionItem)
    # Notification
    notification_policy = StringField(
        choices=[("D", "disable"), ("R", "register"), ("G", "To Group")],
        default="D",
    )
    notification_group: NotificationGroup | None = ForeignKeyField(
        NotificationGroup, required=False
    )
    subject_template = StringField()
    # Validation
    action_script: str | None = StringField(required=False)
    # Diagnostic, State Needed

    _rule_cache = cachetools.TTLCache(100, ttl=60)
    _matcher_cache = cachetools.TTLCache(100, ttl=120)

    def __str__(self) -> str:
        return self.name

    @classmethod
    @cachetools.cached(_rule_cache, lock=rule_lock)
    def get_rules_matcher(cls, model_id: str, operation: str) -> tuple[tuple[str, Callable], ...]:
        """Build matcher based on Profile Match Rules"""
        r = {}
        for rule in ReactionRule.objects.filter(
            is_active=True,
            object_model=model_id,
            operations__in=[operation],
        ):
            r[(str(rule.id), rule.preference)] = rule.get_matcher()
        return tuple((x[0], r[x]) for x in sorted(r, key=lambda i: i[1]))

    # def get_json_path(self) -> Path:
    #     return Path(*(quote_safe_path(n.strip()) for n in self.name.split("|"))).with_suffix(
    #         ".json"
    #     )

    @classmethod
    def iter_rules(cls, model_id: str, operation: str, m_ctx: dict[str, Any]) -> Iterable[str]:
        """Iterate rule for object"""
        for rule_id, match in cls.get_rules_matcher(model_id, operation):
            if not match or match(m_ctx):
                yield rule_id
                # check Stop processing

    @classmethod
    def register_change(cls, item: ChangeItem, dry_run: bool = False) -> None:
        """Register Item change"""
        o = item.instance
        if not o:
            return
        if hasattr(o, "get_matcher_ctx"):
            ctx = o.get_matcher_ctx()
        else:
            ctx = {}
        # Getting rule
        for rule_id in ReactionRule.iter_rules(item.model_id, item.op, ctx):
            rule = ReactionRule.get_by_id(rule_id)
            if rule is None:
                continue
            rule.run(o, domains=item.domains, dry_run=dry_run)

    @classmethod
    def register_event(cls, event: Any, dry_run: bool = False) -> None:
        """Register Event for reaction"""

    @cachetools.cachedmethod(
        operator.attrgetter("_matcher_cache"),
        lock=lambda _: matcher_lock,
        key=operator.attrgetter("id"),
    )
    def get_matcher(self) -> Callable | None:
        """Build matcher structure"""
        expr = [mr.get_match_expr() for mr in self.conditions or []]
        # AND
        for mf in self.field_data or []:
            e = mf.get_match_expr()
            if e:
                expr.append(e)
        if not expr:
            return None
        if len(expr) == 1:
            return build_matcher(expr[0])
        return build_matcher({"$or": expr})

    def is_match(self, o) -> bool:
        """Local Match rules"""
        matcher = self.get_matcher()
        if not matcher:
            return True
        ctx = o.get_matcher_ctx()
        return matcher(ctx)

    def get_effective_rule(self) -> ReactionRule | None:
        """Effective rule for Replace Rule settings"""
        return self

    def get_action_ctx(self, o) -> dict[str, Any]:
        """Create action context (to env)"""
        # r = {"obj": o}
        r = {}
        if hasattr(o, "get_action_ctx"):
            r |= o.get_action_ctx()
        if hasattr(o, "get_caps"):
            caps = o.get_caps()
        else:
            caps = {}
        for i in self.field_data:
            if i.field and hasattr(o, i.field):
                name = i.set_context or i.field
                r[name] = getattr(o, i.field, None)
            if caps and i.capability and i.capability.name in caps:
                name = i.set_context or i.capability.name
                r[name] = caps[i.capability.name]
        return r

    def iter_actions(self, o) -> list[tuple[ActionType, dict[str, Any], JobRequest]]:
        """
        1. Handler
        2. Script/Command Action
        3. Object Action
        4. Notify
        """
        for a in self.actions:
            if not a.action.is_supported(o):
                continue
            cfg = a.get_config()
            if cfg:
                yield a.action, cfg, a.action.get_job(o, **cfg)

    def get_config(self) -> None:
        """Getting config for router"""

    def iter_affected_rules(
        self,
        domains: list[Any],
    ) -> Iterable[tuple[ReactionRule, Any, AffectedRule]]:
        """Iterate over affected Rules"""
        # self ?
        for model_id, oid in domains or []:
            m = get_model(model_id)
            o = m.get_by_id(oid)  # ty: ignore[missing-union-attribute]
            m_ctx = o.get_matcher_ctx()
            # yield ctx
            for a_rule in self.affected_rules:
                if a_rule.model_id and a_rule.model_id != model_id:
                    continue
                if a_rule.rule:
                    yield a_rule.rule, o, a_rule
                    continue
                for rule_id in ReactionRule.iter_rules(model_id, a_rule.op, m_ctx):
                    rule = ReactionRule.get_by_id(rule_id)
                    yield rule, o, a_rule

    def run_actions(
        self,
        o: Any,
        user: Any | None = None,
        dry_run: bool = False,
        logger: logging.Logger | None = None,
        **kwargs,
    ) -> None:
        """"""
        logger = logger or react_logger
        jobs = []
        ctx = self.get_action_ctx(o)
        ctx |= kwargs
        logger.info("[%s] Run Action for rule: '%s' in context: %s", self.name, o, ctx)
        for num, ra in enumerate(self.actions):
            if ra.run != "A":
                continue
            if not ra.action.is_supported(o):
                logger.info("[%s] Not supported Action '%s' for: %s", self.name, ra.action, str(o))
                continue
            ctx = ra.get_context()
            ctx |= kwargs
            cfg = ra.get_config(**ctx)
            if self.execute_policy == "R":
                r = ra.action.run_action(
                    o, key=cfg.pop("key"), cfg=cfg, user=user, dry_run=dry_run, **ctx
                )
                self.processed_result(o, r)
            else:
                req = ra.action.get_job_request(o, cfg=cfg, user=user, dry_run=dry_run, **ctx)
                if self.execute_policy == "A":
                    req.require_approval = True
                jobs.append(req)
        if jobs:
            req = JobRequest(name=f"Reaction On {o} bu Rule {self.name}", jobs=jobs)
            # Locks for ManagedObject
            req.submit()

    def run(
        self,
        o: Any,
        domains: list[tuple[str, str]] | None = None,
        user: Any | None = None,
        dry_run: bool = False,
        logger: logging.Logger | None = None,
    ) -> None:
        """Run Rule for instance"""
        # logger = logger or react_logger
        processed_rule = set()
        domain_ctx = {}
        acton_ctx = self.get_action_ctx(o)
        # Reaction - Action API (Topology ?)
        # Locks for ManagedObject
        for rule, domain, cfg in self.iter_affected_rules(domains):
            if rule.id in processed_rule:
                continue
            if cfg.extend_ctx:
                domain_ctx |= rule.get_action_ctx(domain)
                domain_ctx["domain"] = domain
            processed_rule.add(rule.id)
            if cfg.suppress_action:
                continue
            rule.run_actions(domain, user=user, dry_run=dry_run, logger=logger, **acton_ctx)
        # Add Domain Ctx
        # Action Command, Required ManagedObject ? Process Topology
        # Result API
        self.run_actions(o, user=user, dry_run=dry_run, logger=logger, **domain_ctx)
        # Mege Action by Managed Object -. Actions
        # Run: As Command, As Job
        # iter_topology
        # get_effective_path ? multiple path
        # Send Result
        # if self.notification_policy == "G" and self.notification_group:
        #    self.notification_group.render_message()

    def processed_result(self, o, result) -> None:
        """Result operation"""
        # Success
        # Failed
        # Register Result to Audit
