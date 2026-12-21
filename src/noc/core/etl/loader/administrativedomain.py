# ----------------------------------------------------------------------
# Administrative Domain loader
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules
from noc.models.administrativedomain import AdministrativeDomain as AdministrativeDomainModel

from ..models.administrativedomain import AdministrativeDomain
from .base import BaseLoader


class AdminitstrativeDomainLoader(BaseLoader):
    """
    Administrative Domain loader
    """

    name = "administrativedomain"
    model = AdministrativeDomainModel
    data_model = AdministrativeDomain
