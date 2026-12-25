# ----------------------------------------------------------------------
# Test FTSMixin contract
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
import pytest

# NOC modules
from noc.core.model.mixins.fts import FTSData, FTSMixin
from noc.models import FTS_MODELS, get_model, iter_model_id
from noc.models.cpe import CPE
from noc.models.label import Label
from noc.models.textindex import TextIndex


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
    Every FTSMixin member must override the contract stubs;
    FTSMixin.__init_subclass__ enforces it at class creation, this
    guards against bypassing the mixin checks.
    """
    for model_id in iter_model_id():
        model = get_model(model_id)
        if not issubclass(model, FTSMixin):
            continue
        assert model.get_index is not FTSMixin.get_index, f"{model_id}: get_index is not overridden"
        assert (
            model.get_search_result_url.__func__ is not FTSMixin.get_search_result_url.__func__
        ), f"{model_id}: get_search_result_url is not overridden"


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


def test_cpe_fts_incremental(db_mongo: None) -> None:
    """
    MongoEngine FTS models (CPE) get the TextIndex entry maintained
    automatically: created on save, refreshed on update, removed on
    delete; the label payload lands in the tags field.
    """
    global_id = "fts-cpe-test"
    # CPE validates its own labels on save (LabelMixin); the label must
    # be permitted for the managed object scope (enable_managedobject)
    label = Label.objects.create(name="fts-label", allow_models=["sa.ManagedObject"])
    cpe = CPE.objects.create(
        global_id=global_id, address="192.0.2.77", description="fts cpe", labels=["fts-label"]
    )
    try:
        q = {"model": "inv.CPE", "object": str(cpe.id)}
        doc = TextIndex._get_collection().find_one(q)
        assert doc is not None, "CPE save did not create the TextIndex entry"
        assert global_id in doc["title"]
        assert "192.0.2.77" in doc["content"]
        assert "fts cpe" in doc["content"]
        assert doc["tags"] == ["fts-label"]
        # Update
        cpe.description = "fts cpe updated"
        cpe.save()
        doc = TextIndex._get_collection().find_one(q)
        assert doc is not None
        assert "fts cpe updated" in doc["content"]
    finally:
        cpe.delete()
    assert (
        TextIndex._get_collection().find_one({"model": "inv.CPE", "object": str(cpe.id)}) is None
    ), "CPE delete did not remove the TextIndex entry"
    label.delete()


def test_cpe_fts_index_data(db_mongo: None) -> None:
    """
    get_index() must return the FTSData contract type, not a dict;
    the signature is statically enforced, this guards the payload
    contents and the label pass-through to the tags field.
    """
    global_id = "fts-cpe-data"
    cpe = CPE.objects.create(global_id=global_id, address="192.0.2.79")
    try:
        data = cpe.get_index()
        assert isinstance(data, FTSData), "get_index() must return FTSData"
        assert data.title.startswith(global_id)
        assert "192.0.2.79" in data.content
        assert cpe.global_id in data.card
        assert data.labels == []
    finally:
        cpe.delete()


def test_cpe_fts_update_index_none_removes_entry(db_mongo: None, monkeypatch) -> None:
    """
    When get_index() returns None (indexing disabled for the object),
    update_index() must remove the existing TextIndex entry instead of
    leaving it stale.
    """
    global_id = "fts-cpe-none"
    cpe = CPE.objects.create(global_id=global_id, address="192.0.2.78")
    try:
        assert (
            TextIndex._get_collection().find_one({"model": "inv.CPE", "object": str(cpe.id)})
            is not None
        )
        monkeypatch.setattr(CPE, "get_index", lambda self: None)
        TextIndex.update_index(CPE, cpe)
        assert (
            TextIndex._get_collection().find_one({"model": "inv.CPE", "object": str(cpe.id)})
            is None
        ), "update_index did not remove the entry when get_index() returned None"
    finally:
        cpe.delete()
