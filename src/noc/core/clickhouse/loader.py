# ----------------------------------------------------------------------
# Model loader
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules
from noc.core.loader.base import BaseLoader

from .model import Model


class ModelLoader(BaseLoader):
    name = "bi"
    base_cls = Model
    # ClickHouse model modules live in the flat model package under the
    # ch/ subpackage (a separate ORM world: CH tables, not DB records)
    base_path = ("models", "ch")

    def is_valid_class(self, kls, name):
        if not hasattr(kls, "_meta"):
            return False
        return getattr(kls._meta, "db_table", None) == name


# Create singleton object
loader = ModelLoader()
