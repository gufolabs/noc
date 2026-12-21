# ----------------------------------------------------------------------
# Auth Profile Loader
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules
from noc.models.authprofile import AuthProfile as AuthProfileModel

from ..models.authprofile import AuthProfile
from .base import BaseLoader


class AuthProfileLoader(BaseLoader):
    """
    Managed Object Profile loader
    """

    name = "authprofile"
    model = AuthProfileModel
    data_model = AuthProfile
