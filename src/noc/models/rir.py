# ---------------------------------------------------------------------
# RIR model
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import time
from urllib.error import URLError
from urllib.parse import urlencode
from urllib.request import urlopen

# Third-party modules
from django.db import models

# NOC modules
from noc.core.model.base import NOCModel
from noc.core.model.decorator import on_delete_check
from noc.core.model.mixins.by_id.model import ModelByIdMixin
from noc.core.model.mixins.model_id.base import ModelIdMixin

from .types.rirdbupdateerror import RIRDBUpdateError  # noqa: F401

RIPE_SYNCUPDATES_URL = "https://syncupdates.db.ripe.net"


@on_delete_check(check=[("peer.Person", "rir"), ("peer.AS", "rir"), ("peer.Maintainer", "rir")])
class RIR(ModelIdMixin, ModelByIdMixin, NOCModel):
    """
    Regional internet registries

    Attributes:
        name: Name
        whois: Whois
    """

    class Meta:
        db_table = "rir"
        app_label = "peer"
        ordering = ["name"]

    _model_id = "peer.RIR"

    name = models.CharField(max_length=64, unique=True)
    whois = models.CharField(max_length=64, blank=True, null=True)

    def __str__(self) -> str:
        return self.name

    def update_rir_db(self, data, maintainer=None):
        """
        Update RIR's database API and returns report
        """
        rir = "RIPE" if self.name == "RIPE NCC" else self.name
        return getattr(self, f"update_rir_db_{rir}")(data, maintainer)

    def update_rir_db_RIPE(self, data, maintainer) -> str | bytes:
        """
        RIPE NCC Update API
        """
        data = [x for x in data.split("\n") if x]  # Strip empty lines
        if maintainer.password:
            data.append(f"password: {maintainer.password}")
        admin = maintainer.admins.all()[0]
        T = time.gmtime()
        data.append(f"changed: {admin.email} {int(T[0]):04}{int(T[1]):02}{int(T[2]):02}")
        data.append("source: RIPE")
        data = "\n".join(data)
        try:
            f = urlopen(url=RIPE_SYNCUPDATES_URL, data=urlencode({"DATA": data}))
            data = f.read()
        except URLError as why:
            data = f"Update failed: {why}"
        return data
