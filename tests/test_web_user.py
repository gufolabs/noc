# ----------------------------------------------------------------------
# Test web user utilities
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

# Third-party modules
import pytest
from django.http import HttpRequest

# NOC modules
from noc.services.web.base.user import logged_user

if TYPE_CHECKING:
    # Third-party modules
    from django.contrib.auth.models import AbstractBaseUser, AnonymousUser


def test_logged_user_returns_authenticated_user() -> None:
    user = SimpleNamespace(is_anonymous=False)
    request = HttpRequest()
    request.user = cast("AbstractBaseUser | AnonymousUser", user)
    assert logged_user(request) is user


def test_logged_user_rejects_anonymous() -> None:
    user = SimpleNamespace(is_anonymous=True)
    request = HttpRequest()
    request.user = cast("AbstractBaseUser | AnonymousUser", user)
    with pytest.raises(AssertionError):
        logged_user(request)
