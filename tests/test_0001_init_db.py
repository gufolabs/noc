# ----------------------------------------------------------------------
# Database initialization test.
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
import pytest

# NOC modules
from tests.database import DatabaseInfo


@pytest.mark.run_on_setup
def test_init_db(database: DatabaseInfo) -> None:
    """Trigger database initialization."""
