# ---------------------------------------------------------------------
# Various GIS helpers
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import xml.dom.minidom


def parse_osm_bounds(tag):
    """
    Parse OSM <bounds> tag
    Args:
        tag: String containing full <bounds ... /> tag
    Returns:
        [minlon, minlat, maxlon, maxlat]

    Examples:
        tag = '<bounds minlat="56.0756000" minlon="43.4516000" '
        'maxlat="56.1294000" maxlon="43.5866000"/>'
        parse_osm_bounds(tag) -> [43.4516, 56.0756, 43.5866, 56.1294]
    """
    doc = xml.dom.minidom.parseString(tag)
    e = doc.getElementsByTagName("bounds")[0]
    return [float(e.getAttribute(n)) for n in ("minlon", "minlat", "maxlon", "maxlat")]
