# ---------------------------------------------------------------------
# Peer module models
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Third-party modules
from django.db import models

# NOC modules
from noc.core.crypto import md5crypt
from noc.core.gridvcs.manager import GridVCSField
from noc.core.model.base import NOCModel
from noc.core.model.decorator import on_delete_check, on_save
from noc.core.model.mixins.by_id.model import ModelByIdMixin
from noc.core.model.mixins.model_id.base import ModelIdMixin
from noc.core.rpsl import rpsl_format

from .person import Person
from .rir import RIR


@on_delete_check(check=[("peer.Organisation", "mnt_ref")])
@on_save
class Maintainer(ModelIdMixin, ModelByIdMixin, NOCModel):
    """
    Attributes:
        maintainer: mntner
        description: description
        password: Password
        extra: extra
        rir: RIR
        admins: admin-c
    """

    class Meta:
        db_table = "maintainer"
        app_label = "peer"

    _model_id = "peer.Maintainer"

    maintainer = models.CharField(max_length=64, unique=True)
    description = models.CharField(max_length=64)
    password = models.CharField(max_length=64, null=True, blank=True)
    rir: RIR = models.ForeignKey(RIR, on_delete=models.CASCADE)
    admins = models.ManyToManyField(Person, db_table="peer_maintainer_admins")
    extra = models.TextField(blank=True, null=True)
    rpsl = GridVCSField("rpsl_maintainer")

    def __str__(self) -> str:
        return str(self.maintainer)

    def get_rpsl(self):
        s = []
        s.append(f"mntner: {self.maintainer}")
        s.append(f"descr: {self.description}")
        if self.password:
            s.append(f"auth: MD5-PW {md5crypt(self.password.encode())}")
        s += [f"admins: {x.nic_hdl}" for x in self.admins.all()]
        s.append(f"mnt-by: {self.maintainer}")
        if self.extra:
            s.append(self.extra)
        return rpsl_format("\n".join(s))

    def touch_rpsl(self) -> None:
        c_rpsl = self.rpsl.read()
        n_rpsl = self.get_rpsl()
        if c_rpsl == n_rpsl:
            return  # Not changed
        self.rpsl.write(n_rpsl)

    def on_save(self) -> None:
        self.touch_rpsl()
