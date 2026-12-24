# ----------------------------------------------------------------------
# InterfaceValidationPolicy
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Future imports

# Python modules
import threading
from collections.abc import Iterable

# Third-party modules
from jinja2 import Template
from mongoengine.document import Document
from mongoengine.fields import EmbeddedDocumentListField, StringField

# NOC modules
from noc.core.model.decorator import on_delete_check
from noc.core.model.mixins.by_id.document import DocumentByIdMixin
from noc.core.model.mixins.model_id.base import ModelIdMixin
from noc.core.models.problem import ProblemItem
from noc.core.mongo.fields import PlainReferenceField

from .confdbquery import ConfDBQuery
from .partials.interfacevalidationrule import InterfaceValidationRule  # noqa: F401

id_lock = threading.Lock()


@on_delete_check(check=[("inv.InterfaceProfile", "interface_validation_policy")])
class InterfaceValidationPolicy(ModelIdMixin, DocumentByIdMixin, Document):
    meta = {
        "collection": "interfacevalidationpolicies",
        "strict": False,
        "auto_create_index": False,
    }
    _model_id = "cm.InterfaceValidationPolicy"

    name = StringField(unique=True, required=True)
    description = StringField()
    filter_query: ConfDBQuery | None = PlainReferenceField(ConfDBQuery)
    rules = EmbeddedDocumentListField(InterfaceValidationRule)

    def __str__(self) -> str:
        return self.name

    def iter_problems(self, engine, ifname: str) -> Iterable[ProblemItem]:
        """
        Check rules against ConfDB engine
        Args:
            engine: ConfDB Engine instance
            ifname: Interface name
        Returns:
            List of problems
        """
        # Check filter query, if any
        if self.filter_query:
            if not self.filter_query.any(engine, ifname=ifname):
                return
        # Process rules
        for rule in self.rules:
            if not rule.is_active:
                continue
            if rule.filter_query:
                if not rule.filter_query.any(engine, ifname=ifname):
                    continue
            for ctx in rule.query.query(engine, ifname=ifname, **rule.query_params):
                if "error" in ctx:
                    tpl = Template(rule.error_text_template)
                    path = [ifname]
                    if rule.error_code:
                        path.append(rule.error_code)
                    yield ProblemItem(
                        alarm_class=rule.alarm_class.name if rule.alarm_class else None,
                        path=path,
                        message=tpl.render(ctx),
                        code=rule.error_code or None,
                        vars={"interface": ifname},
                    )
                    if rule.is_fatal:
                        return
