# ---------------------------------------------------------------------
# Initialize tags
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Build the tag index collection.

    Build the tag index collection in MongoDB from the tags of all managed
    models.
    """

    aliases = ["main.0049_update_tags"]

    def migrate(self) -> None:
        c = self.mongo_db.noc.tags
        for m in [
            "sa_activator",
            "sa_managedobject",
            "sa_commandsnippet",
            "ip_vrfgroup",
            "ip_vrf",
            "ip_prefix",
            "ip_address",
            "ip_addressrange",
            "dns_dnszone",
            "dns_dnszonerecord",
            "vc_vc",
            "peer_as",
            "peer_asset",
            "peer_peer",
        ]:
            for tag, count in self.db.execute(
                f"""
                    SELECT unnest(tags), COUNT(*)
                    FROM {m}
                    GROUP BY 1
                    """
            ):
                c.update_many(
                    {"tag": tag},
                    {"$addToSet": {"models": m}, "$inc": {"count": int(count)}},
                    upsert=True,
                )
