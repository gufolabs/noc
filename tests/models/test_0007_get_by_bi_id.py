# ----------------------------------------------------------------------
# Test .get_by_bi_id()
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
from typing import Any

# NOC modules
from noc.models import DB_MODEL_TYPE


def test_model_get_by_bi_id(models_with_get_by_bi_id: DB_MODEL_TYPE) -> None:
    model: Any = models_with_get_by_bi_id
    assert callable(model.get_by_bi_id)
    r = model.objects.all()[:1]
    if r:
        r = r[0]
        record = model.get_by_bi_id(r.bi_id)
        assert record
        assert record.bi_id == r.bi_id
    else:
        record = model.get_by_bi_id(0)
        assert not record


def test_document_get_by_bi_id(documents_with_get_by_bi_id: DB_MODEL_TYPE) -> None:
    model: Any = documents_with_get_by_bi_id
    assert callable(model.get_by_bi_id)
    r = model.objects.first()
    if r:
        record = model.get_by_bi_id(r.bi_id)
        assert record
        assert record.bi_id == r.bi_id
    else:
        record = model.get_by_bi_id(0)
        assert not record
