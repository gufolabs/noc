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


class TestOsmXmlParser:
    def test_parse_realistic_extract(self) -> None:
        # Real-world extract shape: bounds and relation come before
        # node/way elements; the parser must skip foreign end tags
        # and collect the building way
        xml = (
            b'<?xml version="1.0" encoding="UTF-8"?>\n'
            b'<osm version="0.6" generator="osm2pgsql">\n'
            b'  <bounds minlat="55.70" minlon="37.50" maxlat="55.71" maxlon="37.51"/>\n'
            b'  <relation id="100">\n'
            b'    <member type="way" ref="200" role="outer"/>\n'
            b"  </relation>\n"
            b'  <node id="1" lat="0.0000" lon="0.0000"/>\n'
            b'  <node id="2" lat="0.0000" lon="0.0010"/>\n'
            b'  <node id="3" lat="0.0010" lon="0.0010"/>\n'
            b'  <node id="4" lat="0.0010" lon="0.0000"/>\n'
            b'  <way id="200">\n'
            b'    <nd ref="1"/>\n'
            b'    <nd ref="2"/>\n'
            b'    <nd ref="3"/>\n'
            b'    <nd ref="4"/>\n'
            b'    <tag k="building" v="yes"/>\n'
            b'    <tag k="addr:city" v="TestCity"/>\n'
            b'    <tag k="addr:street" v="Main St"/>\n'
            b'    <tag k="addr:housenumber" v="1"/>\n'
            b"  </way>\n"
            b"</osm>"
        )
        # Python modules
        from io import BytesIO

        # NOC modules
        from noc.gis.parsers.geocoding.osm import OSMXMLParser

        feeded: list[tuple[str, str, tuple[float, float]]] = []
        p = OSMXMLParser()
        p.feed_building = lambda b_id, addr, coords: feeded.append((b_id, addr, coords))
        p.parse(BytesIO(xml))
        assert len(p.nodes) == 4
        assert len(feeded) == 1
        b_id, addr, (lon, lat) = feeded[0]
        assert b_id == "200"
        assert "TestCity" in addr
        assert "Main St" in addr
        # Way centroid (square 0..0.001 x 0..0.001) is its center
        assert abs(lon - 0.0005) < 1e-6
        assert abs(lat - 0.0005) < 1e-6
