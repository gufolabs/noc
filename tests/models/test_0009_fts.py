# ----------------------------------------------------------------------
# Test FTSMixin contract
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
import pytest

# NOC modules
from noc.core.model.mixins.fts import FTSMixin
from noc.models import FTS_MODELS, get_model, iter_model_id


@pytest.mark.parametrize("model_id", list(iter_model_id()), ids=str)
def test_fts_mixin_membership(model_id: str) -> None:
    """
    FTSMixin membership must exactly match the FTS_MODELS list;
    a model either has the mixin (and is indexed) or does not.
    """
    model = get_model(model_id)
    assert issubclass(model, FTSMixin) == (model_id in FTS_MODELS), (
        f"{model_id}: FTSMixin membership differs from FTS_MODELS"
    )


def test_fts_contract() -> None:
    """
    Every FTSMixin member must implement the contract methods;
    FTSMixin.__init_subclass__ enforces it at class creation, this
    guards against bypassing the mixin checks.
    """
    for model_id in iter_model_id():
        model = get_model(model_id)
        if not issubclass(model, FTSMixin):
            continue
        assert hasattr(model, "get_index"), f"{model_id}: get_index is missing"
        assert hasattr(model, "get_search_result_url"), (
            f"{model_id}: get_search_result_url is missing"
        )


def test_fts_models_resolvable() -> None:
    """
    Every FTS_MODELS key must resolve to a registered model; this
    catches stale keys (e.g. a model_id change) that would break
    ``./noc index rebuild``.
    """
    known = set(iter_model_id())
    for model_id in FTS_MODELS:
        assert model_id in known, f"FTS_MODELS lists unknown model: {model_id}"
        assert issubclass(get_model(model_id), FTSMixin), (
            f"FTS_MODELS lists {model_id} without FTSMixin"
        )
