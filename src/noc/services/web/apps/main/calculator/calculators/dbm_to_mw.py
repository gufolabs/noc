# ---------------------------------------------------------------------
# dBm to mW conversion
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Third-party modules
from django import forms

# NOC modules
from noc.core.convert.dbm import dbm2mw, mw2dbm
from noc.core.i18n import t

from .base import BaseCalculator


class CalculatorForm(forms.Form):
    value = forms.DecimalField(required=True)
    measure = forms.ChoiceField(
        required=True, choices=[("dbm", t("choice-dbm")), ("mw", t("choice-mw"))]
    )


class Calculator(BaseCalculator):
    name = "dbm2mw"
    title = "dBm to mW"
    form_class = CalculatorForm

    # ty: ignore[incompatible-method-override]  # form-driven calculator, dynamic dispatch
    def calculate(self, value, measure):
        if measure == "dbm":
            r = [("dBm", value), ("mW", dbm2mw(value))]
        else:  # mW
            r = [("dBm", mw2dbm(value)), ("mW", value)]
        return r
