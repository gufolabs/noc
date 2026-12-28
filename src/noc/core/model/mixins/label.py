# ----------------------------------------------------------------------
# Label mixin: label normalization, effective labels and label flow
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

"""
Label support.

LabelMixin
    Mixin declaring that a model supports labels: the ``labels``
    field, the ``effective_labels`` field and the label flow (the
    effective labels collected from related objects).

Subclasses must provide the ``effective_labels`` field. On save the
mixin normalizes ``labels`` and rebuilds ``effective_labels``; the
rebuild acts as a self-healing pass: a label that is no longer
permitted by the receiving policy drops out on the next save.

Receiving policies
    ``can_have_label(label)`` (classmethod) answers whether a label
    may exist on the model at all; an explicitly set label that
    fails it raises ValueError on save.
    ``can_receive_label(label)`` (classmethod) answers whether a
    label may be received by the label flow; its default is
    ``can_have_label``. Models override it to narrow the flow.

Label flow hints
    ``iter_effective_labels()`` (instance method) yields the lists
    of labels contributed by related objects.
    ``iter_lazy_labels(obj)`` (classmethod) yields the lazy labels
    the model contributes to related objects; by default it yields
    ``noc::<label_category>::<name>::=`` when ``label_category`` is
    set.
    ``label_category`` together with ``label_match_ops`` ensures the
    ``noc::<category>::<name>::<op>`` match labels on save
    (``label_parent_ops`` extends the set to the parent name).

``enable_setting`` names the boolean setting of the ``Label``
document that governs the default ``can_have_label`` policy.

This module must not import ``noc.models`` at module level; the
``Label`` model is imported lazily inside the signal handlers.
"""

# Python modules
import re
from collections.abc import Iterable
from types import ModuleType
from typing import TYPE_CHECKING, Any, ClassVar

# Third-party modules
from django.db.models import signals as django_signals
from mongoengine.document import Document


class LabelMixin:
    """
    Label support.

    Subclasses must provide the ``effective_labels`` field; the
    ``labels`` field is optional (match-label-only models). On save
    the mixin normalizes ``labels`` and rebuilds
    ``effective_labels`` through the receiving policies.

    Attributes:
        enable_setting: The ``Label`` boolean setting governing the
            default ``can_have_label`` policy.
        label_category: The label category of this model, used by
            the default ``iter_lazy_labels`` and by the match label
            wiring.
        label_match_ops: The match label operations ensured on save
            (``None`` disables the match label wiring).
        label_parent_ops: The additional match label operations
            ensured on the parent name (requires ``parent``).
    """

    enable_setting: ClassVar[str | None] = None
    label_category: ClassVar[str | None] = None
    label_match_ops: ClassVar[set[str] | None] = None
    label_parent_ops: ClassVar[set[str] | None] = None

    if TYPE_CHECKING:

        @classmethod
        def get_model_id(cls) -> str:
            """The explicit model id (ModelIdMixin contract)."""

            raise NotImplementedError

    def __init_subclass__(cls, **kwargs) -> None:
        super().__init_subclass__(**kwargs)
        # Django re-adds the fields to the class only after
        # type.__new__, so the field check applies to MongoEngine only;
        # the Django members are covered by the registry tests
        if issubclass(cls, Document):
            # Third-party modules
            from mongoengine import signals as mongo_signals

            assert hasattr(cls, "effective_labels"), (
                f"{cls.__name__} must define the effective_labels field"
            )
            _wire_signals(mongo_signals, cls)
        else:
            _wire_signals(django_signals, cls)

    @classmethod
    def iter_effective_labels(cls, instance) -> Iterable[list[str]]:
        """
        Yield the lists of labels contributed by related objects.

        The default yields the own labels only; models with the
        label flow override it.

        Args:
            instance: The model instance.

        Yields:
            Lists of label names.
        """
        yield list(getattr(instance, "labels", None) or [])

    @classmethod
    def iter_lazy_labels(cls, instance: Any) -> Iterable[str]:
        """
        Yield the lazy labels contributed to related objects.

        The default yields ``noc::<label_category>::<name>::=`` when
        ``label_category`` is set; models with a custom lazy label
        scheme (hierarchy, prefix filter) override it.

        Args:
            instance: The model instance providing the name.

        Yields:
            Label names.
        """
        if cls.label_category is not None:
            yield f"noc::{cls.label_category}::{instance.name}::="

    @classmethod
    def can_have_label(cls, label: str) -> bool:
        """
        Return whether a label may exist on this model at all.

        The default policy is the ``enable_setting`` of the
        ``Label`` document (wildcard cascade) or the label
        ``allow_models`` list.

        Args:
            label: The label name.

        Returns:
            Whether the label is permitted on this model.
        """
        # NOC modules
        from noc.models.label import Label

        if cls.enable_setting is not None:
            return Label.get_effective_setting(label, setting=cls.enable_setting)
        return Label.has_model(label, cls.get_model_id())

    @classmethod
    def can_receive_label(cls, label: str) -> bool:
        """
        Return whether a label may be received by the label flow.

        The default is :meth:`can_have_label`; models override it to
        narrow the flow.

        Args:
            label: The label name.

        Returns:
            Whether the label may flow into this model.
        """
        return cls.can_have_label(label)


def _wire_signals(signals: ModuleType, cls: type[LabelMixin]) -> None:
    """
    Connect the label signal handlers for the model class.

    Args:
        signals: The store signal module (Django or MongoEngine).
        cls: The model class.
    """
    signals.pre_save.connect(_label_pre_save, sender=cls, weak=False)
    if has_lazy_labels(cls):
        signals.post_init.connect(_label_post_init, sender=cls, weak=False)
    if cls.label_match_ops is not None:
        assert cls.label_category is not None, (
            f"{cls.__name__} with label_match_ops requires label_category"
        )
        signals.post_save.connect(
            _label_match_labels_post_save(
                cls.label_category, cls.label_match_ops, cls.label_parent_ops
            ),
            sender=cls,
            weak=False,
        )


def has_lazy_labels(cls: type[LabelMixin]) -> bool:
    """
    Return whether the class contributes lazy labels.

    Args:
        cls: The model class.

    Returns:
        Whether the rename tracking is required for the class.
    """
    return cls.label_category is not None or "iter_lazy_labels" in cls.__dict__


def _label_pre_save(sender, instance=None, document=None, *args, **kwargs) -> None:
    """
    Normalize ``labels`` and rebuild ``effective_labels`` on save.

    Args:
        sender: The model class.
        instance: The Django model instance.
        document: The MongoEngine document.
        *args: Positional signal arguments.
        **kwargs: Keyword signal arguments.
    """
    if instance is None:
        instance = document
    assert instance is not None
    # NOC modules
    from noc.models.label import MATCH_OPS, Label

    if hasattr(instance, "labels"):
        instance.labels = Label.merge_labels([instance.labels or []])
    el = Label.build_effective_labels(instance, sender)
    if not instance.effective_labels or el != set(instance.effective_labels):
        instance.effective_labels = sorted(el)
    if has_lazy_labels(sender) and instance.name != instance._last_name:
        for label in Label.objects.filter(
            name=re.compile(f"noc::.+::{instance._last_name}::[{''.join(MATCH_OPS)}]")
        ):
            label.delete()


def _label_post_init(sender, instance=None, document=None, *args, **kwargs) -> None:
    """
    Remember the last name for the lazy label rename cleanup.

    Args:
        sender: The model class.
        instance: The Django model instance.
        document: The MongoEngine document.
        *args: Positional signal arguments.
        **kwargs: Keyword signal arguments.
    """
    if instance is None:
        instance = document
    assert instance is not None
    instance._last_name = instance.name


def _label_match_labels_post_save(category, allowed_op, parent_op):
    """
    Build the post_save handler ensuring the match labels.

    Args:
        category: The label category.
        allowed_op: The permitted match label operations.
        parent_op: The additional operations ensured on the parent.

    Returns:
        The post_save signal handler.
    """

    def on_post_save(sender, instance=None, document=None, *args, **kwargs) -> None:
        if instance is None:
            instance = document
        assert instance is not None
        # NOC modules
        from noc.models.label import MATCH_OPS, Label

        ops = MATCH_OPS if allowed_op is None else MATCH_OPS.intersection(allowed_op)
        for op in ops:
            if parent_op and getattr(instance, "parent", None):
                for pop in parent_op:
                    Label.ensure_label(
                        f"noc::{category}::{instance.parent.name}::{pop}",
                        [instance.get_model_id()],
                        is_protected=False,
                    )
            Label.ensure_label(
                f"noc::{category}::{instance.name}::{op}",
                [instance.get_model_id()],
                is_protected=False,
            )

    return on_post_save
