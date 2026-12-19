# ----------------------------------------------------------------------
# Test .get_by_id()
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
from typing import Any

# Third-party modules
import bson

# NOC modules
from noc.models import DB_MODEL_TYPE
from tests.database import DatabaseInfo


def test_model_get_by_id(models_with_get_by_id: DB_MODEL_TYPE, database: DatabaseInfo) -> None:
    model: Any = models_with_get_by_id
    assert callable(model.get_by_id)
    r = model.objects.all()[:1]
    if r:
        r = r[0]
        record = model.get_by_id(r.pk)
        assert record
        assert record.pk == r.pk
    else:
        record = model.get_by_id(0)
        assert not record


def test_document_get_by_id(
    documents_with_get_by_id: DB_MODEL_TYPE, database: DatabaseInfo
) -> None:
    model: Any = documents_with_get_by_id
    assert callable(model.get_by_id)
    r = model.objects.first()
    if r:
        record = model.get_by_id(r.pk)
        assert record
        assert record.pk == r.pk
        record = model.get_by_id(str(r.pk))
        assert record
        assert record.pk == r.pk
    else:
        record = model.get_by_id(bson.ObjectId())
        assert not record
        record = model.get_by_id("000000000000000000000000")
        assert not record
