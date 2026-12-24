# ----------------------------------------------------------------------
# Test LabelMixin contract
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules
from noc.core.model.mixins.label import LabelMixin
from noc.models import LABEL_MODELS, get_model, iter_model_id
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


def test_label_models_registry() -> None:
    """
    The LABEL_MODELS registry must stay in sync with the LabelMixin
    members that declare enable_setting.

    Documented exceptions:

    - ``fm.ActiveAlarm`` is listed without LabelMixin: it supports
      labels with a hand-written policy (hot path; the effective
      labels carry the alarm severity).
    - ``vc.VLANProfile``, ``vc.VPNProfile`` and ``sla.SLAProfile``
      carry their own setting in the registry (the UI allow_models
      mapping) while their enable_setting points to the parent
      entity (the profile validates against the parent).
    - The ``not_listed`` members are intentionally absent from the
      registry: their setting is read directly from the Label
      boolean field (there is no UI allow_models mapping).
    """
    no_mixin_exceptions = {"fm.ActiveAlarm"}
    setting_exceptions = {
        "vc.VLANProfile": "enable_vlanprofile",
        "vc.VPNProfile": "enable_vpnprofile",
        "sla.SLAProfile": "enable_slaprofile",
    }
    not_listed = {
        "inv.CPE": "enable_managedobject",
        "inv.CPEProfile": "enable_cpeprofile",
        "inv.InterfaceProfile": "enable_interface",
        "inv.SubInterface": "enable_interface",
        "vc.L2Domain": "enable_l2domain",
        "vc.L2DomainProfile": "enable_l2domain",
    }
    # Registry -> model
    for model_id, setting in LABEL_MODELS.items():
        model = get_model(model_id)
        if model_id in no_mixin_exceptions:
            assert not issubclass(model, LabelMixin), (
                f"{model_id} is a documented no-mixin exception but has the mixin"
            )
            continue
        assert issubclass(model, LabelMixin), f"{model_id} is listed without LabelMixin"
        expected = setting_exceptions.get(model_id, model.enable_setting)
        assert setting == expected, f"{model_id}: registry setting {setting} != {expected}"
    # Model -> registry
    for model_id in iter_model_id():
        model = get_model(model_id)
        if model_id in not_listed:
            assert issubclass(model, LabelMixin), f"{model_id} exception lost the mixin"
            assert model.enable_setting == not_listed[model_id], (
                f"{model_id}: enable_setting drifted from the documented value"
            )
            assert model_id not in LABEL_MODELS
            continue
        if not issubclass(model, LabelMixin) or model.enable_setting is None:
            continue
        assert model_id in LABEL_MODELS, (
            f"{model_id} has enable_setting but is not listed in LABEL_MODELS"
        )
