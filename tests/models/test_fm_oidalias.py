# ----------------------------------------------------------------------
# OIDAlias tests
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules
from noc.models.oidalias import OIDAlias


def test_rewrite_skips_empty_to_oid() -> None:
    # Reset cache to rebuild it from the database
    OIDAlias.cache = None
    try:
        # Alias with an empty target must be skipped, not crash cache init
        bad = OIDAlias(rewrite_oid="9.9.1", to_oid=None)
        bad.save()
        good = OIDAlias(rewrite_oid="9.9.2", to_oid="1.0.88.2.1")
        good.save()
        try:
            assert OIDAlias.rewrite("9.9.2.3.4") == "1.0.88.2.1.3.4"
            assert OIDAlias.rewrite("9.9.1.3.4") == "9.9.1.3.4"
        finally:
            good.delete()
            bad.delete()
    finally:
        OIDAlias.cache = None
