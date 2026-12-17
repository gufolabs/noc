# ---------------------------------------------------------------------
# as, asset, peer tags
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.core.migration.base import BaseMigration
from noc.core.model.fields import AutoCompleteTagsField


class Migration(BaseMigration):
    """Add tags to AS numbers, assets and peers.

    Add the tags field to AS numbers, assets and peers.
    """

    aliases = ["peer.0033_tags"]
    TAG_MODELS = ["peer_as", "peer_asset", "peer_peer"]

    def migrate(self) -> None:
        for m in self.TAG_MODELS:
            self.db.add_column(m, "tags", AutoCompleteTagsField(null=True, blank=True))
