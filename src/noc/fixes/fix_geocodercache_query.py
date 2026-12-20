# ---------------------------------------------------------------------
# Convert legacy PoP links
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import logging

# NOC modules
from noc.gis.models.geocodercache import GeocoderCache

logger = logging.getLogger("fix")


def fix() -> None:
    for o in GeocoderCache.objects.all():
        nq = GeocoderCache.clean_query(o.query)
        if nq != o.query:
            logger.info("%s -> %s", o.query, nq)
            GeocoderCache(
                hash=GeocoderCache.get_hash(nq),
                query=nq,
                geocoder=o.geocoder,
                path=o.path,
                lon=o.lon,
                lat=o.lat,
                error=o.error,
                expires=o.expires,
            ).save()
            o.delete()
