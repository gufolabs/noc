# ---------------------------------------------------------------------
# Fix PoP links
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.inv.util.pop_links import LinkedPoP
from noc.models.object import Object
from noc.models.objectmodel import ObjectModel


def fix() -> None:
    pop_models = ObjectModel.objects.filter(name__startswith="PoP |").values_list("id")
    for p in Object.objects.timeout(False).filter(model__in=pop_models).values_list("id"):
        lp = LinkedPoP(p)
        lp.update_links()
