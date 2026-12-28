# ----------------------------------------------------------------------
# Capabilities mixin for MongoEngine documents
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

"""
Capabilities support for MongoEngine documents.

This module imports MongoEngine-related types only, never Django.
"""

# Python modules
import logging
from collections.abc import Iterable
from typing import TYPE_CHECKING, Any, Protocol, runtime_checkable

# NOC modules
from noc.core.caps.types import CapsConfig, CapsValue
from noc.core.change.decorator import get_applied_rules, get_datastreams, get_domains
from noc.core.change.model import ChangeField
from noc.core.change.policy import change_tracker
from noc.core.models.inputsources import InputSource

from .base import CapsHost, CapsMixin

if TYPE_CHECKING:
    # NOC modules
    from noc.models.partials.capsitem import CapsItem

caps_logger = logging.getLogger(__name__)


@runtime_checkable
class DocumentCapsHost(CapsHost, Protocol):
    """
    Protocol for MongoEngine documents with caps storage.
    """

    pk: str
    caps: list[CapsItem]
    effective_labels: list[str]

    def get_model_id(self) -> str: ...

    def update(self, **kwargs: Any) -> int: ...


class DocumentCapsMixin(CapsMixin):
    """
    Capabilities support for MongoEngine documents.

    When inheriting, the mixin must be listed before the Document base
    class so that its capability methods take precedence in the method
    resolution order.

    Example:
        class SLAProbe(DocumentBiSyncMixin, DocumentCapsMixin, Document):
            name = StringField(required=True)
    """

    # ty: ignore[incompatible-method-override]  # self narrowed to store host protocol
    def iter_caps(
        self: DocumentCapsHost, scope: str | None = None, include_default: bool = False
    ) -> Iterable[CapsValue]:
        """Iterate over document capabilities"""
        # NOC modules
        from noc.models.capability import Capability

        configs = self.get_caps_config()
        processed: set[str] = set()
        for ci in self.caps or []:
            if scope and scope != ci.scope:
                continue
            try:
                cs = InputSource(ci.source or "manual")
            except ValueError:
                cs = InputSource.UNKNOWN
            cv = ci.value
            cv = ci.capability.clean_value(cv)
            yield CapsValue(
                capability=ci.capability,
                value=cv,
                source=cs,
                scope=ci.scope or None,
                config=configs.get(str(ci.capability.pk), CapsConfig()),
            )
            processed.add(str(ci.capability.pk))
        if not include_default:
            return
        for cid, cfg in configs.items():
            c = Capability.get_by_id(cid)
            if not c or str(c.pk) in processed:
                continue
            yield CapsValue(
                capability=c,
                value=c.clean_value(cfg.default_value) if cfg.default_value else None,
                source=InputSource.CONFIG,
                config=cfg,
            )

    # ty: ignore[incompatible-method-override]  # self narrowed to store host protocol
    def save_caps(
        self: DocumentCapsHost,
        caps: list[CapsValue],
        dry_run: bool = False,
        bulk: Any | None = None,
        changed_fields: list[ChangeField] | None = None,
    ) -> None:
        """Persist capability items to the MongoDB database"""
        # NOC modules
        from noc.models.partials.capsitem import CapsItem

        prev_labels: set[str] = set()
        caps_labels: set[str] = set()
        new_caps: list[CapsItem] = []
        for c in caps:
            new_caps.append(
                CapsItem(
                    capability=c.capability,
                    value=c.value,
                    source=c.source.value,
                    scope=c.scope or "",
                )
            )
            if c.config.set_label:
                caps_labels |= set(c.get_labels() or ()) | {c.config.set_label}
        for c in self.iter_caps():
            if c.config.set_label and frozenset(c.get_labels() or ()) - caps_labels:
                prev_labels |= set(c.get_labels() or ()) | {c.config.set_label}
        self.caps = new_caps
        if dry_run or getattr(self, "_created", False):
            return
        set_op: dict[str, Any] = {"caps": self.caps}
        changed_fields = changed_fields or []
        # Update database include effective labels directly
        # to avoid full save
        if hasattr(self, "effective_labels") and (caps_labels or prev_labels):
            obj_labels = set(self.effective_labels or [])
            if obj_labels and prev_labels:
                obj_labels -= set(prev_labels)
            if caps_labels:
                obj_labels.update(caps_labels)
            changed_fields.append(ChangeField(field="effective_labels", new=sorted(obj_labels)))
            set_op["effective_labels"] = sorted(obj_labels)
        # Register changes
        change_tracker.register(
            "update",
            self.get_model_id(),
            str(self.pk),
            fields=changed_fields,
            audit=True,
            datastreams=get_datastreams(self),
            domains=get_domains(self, changed_fields),
            reactions_rules=get_applied_rules(self, "update", changed_fields=changed_fields),
            caps=[cf.field for cf in changed_fields or []],
        )
        self.update(**set_op)
        on_save_caps = getattr(self, "on_save_caps", None)
        if on_save_caps is not None:
            on_save_caps(changed_fields, dry_run=dry_run)
