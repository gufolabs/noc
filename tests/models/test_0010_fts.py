# ----------------------------------------------------------------------
# Test FTS index maintenance (TextIndex)
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules
from noc.inv.models.cpe import CPE
from noc.main.models.textindex import TextIndex


def test_cpe_fts_update_index_none_removes_entry(db_mongo: None, monkeypatch) -> None:
    """
    When get_index() returns None (indexing disabled for the object),
    update_index() must remove the existing TextIndex entry instead of
    leaving it stale.
    """
    global_id = "fts-cpe-none"
    cpe = CPE.objects.create(global_id=global_id, address="192.0.2.78")
    try:
        # Seed the index entry explicitly (signal wiring is not exercised here)
        TextIndex.update_index(CPE, cpe)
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
