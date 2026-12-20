# ----------------------------------------------------------------------
# noc.gis.utils.osm unittests
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules
from noc.gis.utils.osm import parse_osm_bounds


class TestParseOsmBounds:
    def test_minlat_first(self) -> None:
        assert parse_osm_bounds(
            '<bounds minlat="56.0756000" minlon="43.4516000" '
            'maxlat="56.1294000" maxlon="43.5866000"/>'
        ) == [43.4516, 56.0756, 43.5866, 56.1294]

    def test_minlon_first_with_origin(self) -> None:
        assert parse_osm_bounds(
            '<bounds minlon="43.4516000" minlat="56.0756000" '
            'maxlon="43.5866000" maxlat="56.1294000" '
            'origin="http://www.openstreetmap.org/api/0.6"/>'
        ) == [43.4516, 56.0756, 43.5866, 56.1294]
