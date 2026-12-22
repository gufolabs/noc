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
