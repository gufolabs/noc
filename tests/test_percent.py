# ----------------------------------------------------------------------
# noc.core.convert.percent unittests
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules
from noc.core.convert.percent import normalize_percent, normalize_range


class TestNormalizePercent:
    def test_zero(self) -> None:
        assert normalize_percent(0.0) == 0.0

    def test_negative_clamped(self) -> None:
        assert normalize_percent(-1.0) == 0.0

    def test_scalar(self) -> None:
        assert normalize_percent(0.34) == 0.34

    def test_above_100_clamped(self) -> None:
        assert normalize_percent(103) == 100.0


class TestNormalizeRange:
    def test_zero_in_range(self) -> None:
        assert normalize_range(0.0, 0.0, 100.0) == 0.0

    def test_below_min_clamped(self) -> None:
        assert normalize_range(-1.0, 0.0, 100.0) == 0.0

    def test_in_range(self) -> None:
        assert normalize_range(0.34, 0.0, 1.0) == 0.34

    def test_above_max_clamped(self) -> None:
        assert normalize_range(103, 0.0, 100.0) == 100.0

    def test_no_max(self) -> None:
        assert normalize_range(103, 0.0) == 103.0
