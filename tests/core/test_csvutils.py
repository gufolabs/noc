# ----------------------------------------------------------------------
# CSV export utility tests
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules
from noc.core.csvutils import csv_export
from noc.models.rir import RIR
from tests.database import DatabaseInfo


def test_csv_export_scalar_fields(database: DatabaseInfo) -> None:
    # Model with scalar fields only: export must not crash on
    # non-vendor attribute access and produce the expected rows
    rir = RIR.objects.create(name="TEST_CSVUTILS", whois="whois.example")
    try:
        out = csv_export(RIR, RIR.objects.filter(name="TEST_CSVUTILS"))
        rows = [row for row in out.splitlines() if row]
        assert rows[0] == "name,whois"
        assert rows[1] == "TEST_CSVUTILS,whois.example"
    finally:
        rir.delete()
