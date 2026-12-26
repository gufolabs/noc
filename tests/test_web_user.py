# ----------------------------------------------------------------------
# Test web user utilities
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
from typing import TYPE_CHECKING, cast

# Third-party modules
from django.http import HttpRequest

# NOC modules
from noc.models.user import User
from noc.services.web.base.user import logged_user

if TYPE_CHECKING:
    # Third-party modules
    from django.contrib.auth.models import AbstractBaseUser


def test_logged_user_returns_request_user() -> None:
    user = User(username="test")
    request = HttpRequest()
    request.user = cast("AbstractBaseUser", user)
    assert logged_user(request) is user
