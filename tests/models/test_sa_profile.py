# ----------------------------------------------------------------------
# sa.Profile tests
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
import bson

# NOC modules
from noc.models.profile import Profile


def test_generic_profile_id() -> None:
    p = Profile.get_generic_profile_id()
    assert p
    assert isinstance(p, bson.ObjectId)
