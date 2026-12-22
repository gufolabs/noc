# ----------------------------------------------------------------------
# Test LabelMixin contract
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules
from noc.core.model.mixins.label import LabelMixin
from noc.models import get_model, iter_model_id
from noc.models.label import Label


def test_label_mixin_contract() -> None:
    """
    Every LabelMixin member must expose the effective_labels field
    and the label policy methods.
    """
    members = []
    for model_id in iter_model_id():
        model = get_model(model_id)
        if not issubclass(model, LabelMixin):
            continue
        members.append(model_id)
        assert hasattr(model, "effective_labels"), (
            f"{model_id}: the effective_labels field is missing"
        )
        for method in (
            "iter_effective_labels",
            "iter_lazy_labels",
            "can_have_label",
            "can_receive_label",
        ):
            assert hasattr(model, method), f"{model_id}: {method} is missing"
        if model.label_match_ops is not None:
            assert model.label_category is not None, (
                f"{model_id}: label_match_ops requires label_category"
            )
    assert members, "no LabelMixin members found in the registry"


def test_label_model_decorators_removed() -> None:
    """
    The @Label.model and @Label.match_labels decorators are replaced
    by the LabelMixin; the classmethods must not exist anymore.
    """
    assert not hasattr(Label, "model"), "Label.model decorator is not removed"
    assert not hasattr(Label, "match_labels"), "Label.match_labels decorator is not removed"


def test_match_only_models_without_labels_field() -> None:
    """
    Match-label-only models without a labels field must survive pre_save
    (build_effective_labels is tolerant of the missing field).
    """
    # Third-party modules
    from mongoengine import signals

    # NOC modules
    from noc.models.pool import Pool
    from noc.models.ttsystem import TTSystem

    for model in (Pool, TTSystem):
        assert "labels" not in model._fields, model
        instance = model(name="x")
        signals.pre_save.send(model, document=instance)  # type: ignore  # noqa: PGH003
        assert instance.effective_labels == []


def test_effective_labels_missing_key_self_heals() -> None:
    """
    A stored document without the effective_labels key (pre-migration
    state) must not crash on save and must be self-healed to [].
    """
    # Third-party modules
    from mongoengine import signals

    # NOC modules
    from noc.models.state import State

    instance = State(name="x")
    instance._data.pop("effective_labels", None)  # type: ignore  # noqa: PGH003
    assert instance.effective_labels is None
    signals.pre_save.send(State, document=instance)
    assert instance.effective_labels == []
