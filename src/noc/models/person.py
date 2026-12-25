# ---------------------------------------------------------------------
# Person models
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Third-party modules
from django.db import models

# NOC modules
from noc.core.gridvcs.manager import GridVCSField
from noc.core.model.base import NOCModel
from noc.core.model.decorator import on_save
from noc.core.model.mixins.by_id.model import ModelByIdMixin
from noc.core.model.mixins.model_id.base import ModelIdMixin
from noc.core.rpsl import rpsl_format, rpsl_multiple

from .rir import RIR


@on_save
class Person(ModelIdMixin, ModelByIdMixin, NOCModel):
    """
    Attributes:
        nic_hdl: nic-hdl
        person: person
        type: type
        address: address
        phone: phone
        fax_no: fax-no
        email: email
        extra: extra
        rir: RIR
    """

    class Meta:
        db_table = "person"
        app_label = "peer"

    _model_id = "peer.Person"

    nic_hdl = models.CharField(max_length=64, unique=True)
    person = models.CharField(max_length=128)
    type = models.CharField(max_length=1, default="P", choices=[("P", "Person"), ("R", "Role")])
    address = models.TextField()
    phone = models.TextField()
    fax_no = models.TextField(blank=True, null=True)
    email = models.TextField()
    rir: RIR = models.ForeignKey(RIR, on_delete=models.CASCADE)
    extra = models.TextField(blank=True, null=True)
    rpsl = GridVCSField("rpsl_person")

    def __str__(self) -> str:
        return f" {self.nic_hdl} ({self.person})"

    def get_rpsl(self):
        s = []
        if self.type == "R":
            s.append(f"role: {self.person}")
        else:
            s.append(f"person: {self.person}")
        s.append(f"nic-hdl: {self.nic_hdl}")
        s += rpsl_multiple("address", self.address)
        s += rpsl_multiple("phone", self.phone)
        s += rpsl_multiple("fax-no", self.fax_no)
        s += rpsl_multiple("email", self.email)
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
