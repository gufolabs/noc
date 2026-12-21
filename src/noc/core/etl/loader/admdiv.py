# ----------------------------------------------------------------------
# Administrative division loader
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules
from noc.models.division import Division

from ..models.admdiv import AdmDiv
from .base import BaseLoader


class AdmDivLoader(BaseLoader):
    """
    Administrative division loader
    """

    name = "admdiv"
    model = Division
    data_model = AdmDiv
