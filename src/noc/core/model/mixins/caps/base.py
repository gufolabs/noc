# ----------------------------------------------------------------------
# Capabilities mixin: shared logic
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

"""
Store-agnostic capability logic.

CapsHost
    Protocol for ORM objects that store capability items.
CapsMixin
    Common capability logic shared by all stores.

This module must not import store-specific ORMs (Django or MongoEngine).
Store-specific mixins live in the sibling :mod:`document` and :mod:`model`
modules.
"""

# Python modules
import logging
from collections.abc import Iterable, Mapping
from typing import Any, Protocol, runtime_checkable

# NOC modules
from noc.core.caps.types import CapsConfig, CapsValue
from noc.core.change.model import ChangeField
from noc.core.models.inputsources import InputSource

caps_logger = logging.getLogger(__name__)


@runtime_checkable
class CapsHost(Protocol):
    """
    Protocol for ORM objects that store capability items.

    Objects that mix in ModelCapsMixin or DocumentCapsMixin
    satisfy this protocol.
    """

    def iter_caps(
        self, scope: str | None = None, include_default: bool = False
    ) -> Iterable[CapsValue]: ...

    def save_caps(
        self,
        caps: list[CapsValue],
        dry_run: bool = False,
        bulk: Any | None = None,
        changed_fields: list[ChangeField] | None = None,
    ) -> None: ...

    def get_caps_config(self) -> dict[str, CapsConfig]: ...


class CapsMixin:
    """
    Common capability logic shared by all stores.

    Methods contributed to the class:
    * update_caps: Update object capabilities
    * set_caps: Set capabilities value
    * reset_caps: Remove caps from object
    * get_caps: Getting effective capabilities
    * get_caps_config: Default (profile based) caps configuration

    Subclasses must implement iter_caps() and save_caps()
    for their specific store. Concrete models inherit through the
    store mixin (DocumentCapsMixin or ModelCapsMixin), which must be
    listed before the Document or NOCModel base class:

    Example:
        class SLAProbe(DocumentBiSyncMixin, DocumentCapsMixin, Document):
            name = StringField(required=True)
    """

    def iter_caps(
        self, scope: str | None = None, include_default: bool = False
    ) -> Iterable[CapsValue]:
        """Iterate over capability items"""
        raise NotImplementedError

    def save_caps(
        self,
        caps: list[CapsValue],
        dry_run: bool = False,
        bulk: Any | None = None,
        changed_fields: list[ChangeField] | None = None,
    ) -> None:
        """Persist capability items"""
        raise NotImplementedError

    def get_caps_config(self) -> dict[str, CapsConfig]:
        """Return dict with local capability config"""
        profile = getattr(self, "profile", None)
        if profile is not None and hasattr(profile, "get_caps_config"):
            return profile.get_caps_config()
        return {}

    def get_caps(
        self: CapsHost, scope: str | None = None, exposed_scope: str | None = None
    ) -> dict[str, Any]:
        """
        Returns a dict of effective object capabilities
        """
        caps: dict[str, Any] = {}
        for c in self.iter_caps(scope=scope):
            if c.name in caps and c.scope:
                continue
            if exposed_scope and (
                not c.config.expose_models or exposed_scope not in c.config.expose_models
            ):
                continue
            caps[c.name] = c.value
        return caps

    def set_caps(
        self: CapsHost,
        key: str,
        value: Any,
        source: str = "manual",
        scope: str | None = None,
    ) -> None:
        """
        Set capability or update
        Args:
            key: Capability name
            value: Capability value
            source: Source setting value
            scope: Capability value scope
        """
        # NOC modules
        from noc.inv.models.capability import Capability

        new_caps: list[CapsValue] = []
        caps = Capability.get_by_name(key)
        if not caps:
            return

        configs = self.get_caps_config()
        value = caps.clean_value(value)
        try:
            src = InputSource(source)
        except ValueError:
            src = InputSource.UNKNOWN
        scope = scope or None
        changed, is_new = False, True
        changed_fields: list[ChangeField] = []
        for item in self.iter_caps():
            if item.capability == caps:
                # Set found scope
                if is_new and item.scope == scope:
                    # Add Manual Source
                    is_new = False
                if item.scope == scope and item.value != value:
                    new_caps.append(item.set_value(value))
                    changed |= True
                    caps_logger.info("Change capability value: %s -> %s", item, value)
                    # Register changes
                    changed_fields = [ChangeField(field=item.name, old=item.value, new=value)]
                    continue
            new_caps.append(item)
        if is_new:
            new_caps.append(
                CapsValue(
                    capability=caps,
                    value=value,
                    source=src,
                    scope=scope or "",
                    config=configs.get(str(caps.pk), CapsConfig()),
                )
            )
            changed |= True
            changed_fields = [ChangeField(field=caps.name or key, old=None, new=value)]
            caps_logger.info("Adding capability: %s", new_caps[-1])
        if changed:
            self.save_caps(new_caps, changed_fields=changed_fields)

    def reset_caps(
        self: CapsHost,
        caps: str | None = None,
        scope: str | None = None,
        source: str | None = None,
    ) -> None:
        """
        Remove caps from object
        Args:
            caps: Caps Name
            scope: Scope name
            source: Source set
        """
        new_caps: list[CapsValue] = []
        changed_fields: list[ChangeField] = []
        src = InputSource(source) if source else None
        changed = False
        for item in self.iter_caps():
            if scope and scope == item.scope:
                changed |= True
                caps_logger.info("Removing capability by scope: %s", scope)
                changed_fields.append(ChangeField(field=item.name, old=str(item.value), new=None))
                continue
            if caps and caps == item.name and (not src or src == item.source):
                changed |= True
                caps_logger.info("Removing capability by name: %s", caps)
                changed_fields.append(ChangeField(field=item.name, old=str(item.value), new=None))
                continue
            new_caps.append(item)
        if changed:
            self.save_caps(new_caps, changed_fields=changed_fields)

    def update_caps(
        self: CapsHost,
        caps: Mapping[str, Any],
        source: str | InputSource,
        scope: str | None = None,
        dry_run: bool = False,
        bulk: Any | None = None,
        logger: logging.Logger | None = None,
    ) -> dict[str, Any]:
        """
        Update existing capabilities with a new ones.
        * if set scope - processed items over that scope
        * if not set scope - priority over if not set scope
        * For source in same scope - priority by default, Manual, Discovery
        Args:
            caps: dict of caps name -> caps value
            source: Source name
            scope: Scope name
            dry_run: Not save changes
            bulk: Changes aggregator
        """
        # NOC modules
        from noc.inv.models.capability import Capability

        o_label = f"{scope or ''}|{self}|{source}"
        if isinstance(source, str):
            try:
                source = InputSource(source)
            except ValueError:
                source = InputSource.UNKNOWN
        # Update existing capabilities
        logger = logger or caps_logger
        new_caps: list[CapsValue] = []
        seen: set[str] = set()
        changed = False
        changed_fields: list[ChangeField] = []
        for ci in self.iter_caps():
            if not scope or (scope and scope == ci.scope):
                seen.add(ci.name)
            if (scope and scope != ci.scope) or (not scope and ci.scope):
                # For Separate scope - skipping update (ETL)
                logger.debug(
                    "[%s] Not changing capability %s: from other scope '%s'",
                    o_label,
                    ci.name,
                    ci.scope or "",
                )
            elif ci.source == InputSource.MANUAL:
                # Manual Source set only for set_caps method
                logger.info(
                    "[%s] Not changing capability %s: Already set with source '%s'",
                    o_label,
                    ci.name,
                    ci.source,
                )
            elif ci.source == InputSource.DATABASE and not ci.scope:
                # Skip Database Caps without source, that set after separate discovery process
                # If not set scope - it clean.
                continue
            elif ci.name in caps:
                value = ci.capability.clean_value(caps[ci.name])
                if ci.value != value:
                    logger.info(
                        "[%s] Changing capability %s: %s -> %s",
                        o_label,
                        ci.name,
                        ci.value,
                        value,
                    )
                    changed_fields.append(
                        ChangeField(
                            field=ci.name,
                            old=ci.value,
                            new=value,
                        )
                    )
                    ci = ci.set_value(value)
                    changed |= True
                else:
                    logger.debug(
                        "[%s] Caps value is same for '%s': Set with source '%s'",
                        o_label,
                        ci.name,
                        ci.source.name,
                    )
            elif ci.name not in caps and source == ci.source:
                logger.info("[%s] Removing capability %s", o_label, ci)
                changed |= True
                changed_fields.append(
                    ChangeField(
                        field=ci.name,
                        old=ci.value,
                        new=None,
                    )
                )
                continue
            new_caps.append(ci)
        # Add new capabilities
        configs = self.get_caps_config()
        for cn in set(caps) - seen:
            c = Capability.get_by_name(cn)
            if not c:
                logger.info("[%s] Unknown capability %s, ignoring", o_label, cn)
                continue
            value = c.clean_value(caps[cn])
            logger.info("[%s] Adding capability %s = %s", o_label, cn, value)
            new_caps.append(
                CapsValue(
                    capability=c,
                    value=value,
                    source=source,
                    scope=scope or "",
                    config=configs.pop(str(c.pk), CapsConfig()),
                )
            )
            changed |= True
            changed_fields.append(
                ChangeField(
                    field=c.name or cn,
                    old=None,
                    new=value,
                )
            )

        if changed or changed_fields:
            logger.info("[%s] Saving changes", o_label)
            self.save_caps(new_caps, dry_run=dry_run, changed_fields=changed_fields)
        # get_caps
        result: dict[str, Any] = {}
        for ci in new_caps:
            result[ci.name] = ci.value
        return result
