# ----------------------------------------------------------------------
# noc.adapters.alstec__24xx unittests
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
import pytest

# NOC modules
from noc.adapters.alstec__24xx.profile import Alstec24xxProfile


class TestNormalizePlatform:
    @pytest.mark.parametrize(
        ("value", "expected"),
        [
            ("ALS24100LVT", "ALS-24100LVT"),
            ("ALS-24100LVT", "ALS-24100LVT"),
            ("ALS24110LVT", "ALS-24110LVT"),
        ],
    )
    def test_normalize_platform(self, value: str, expected: str) -> None:
        assert Alstec24xxProfile().normalize_platform(value) == expected
