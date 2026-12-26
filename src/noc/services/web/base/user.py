# ---------------------------------------------------------------------
# Web user utilities
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Future imports
from __future__ import annotations

# Python modules
from typing import TYPE_CHECKING, cast

# Third-party modules
from django.http import HttpRequest

if TYPE_CHECKING:
    # Third-party modules
    from django.contrib.auth.models import User


def logged_user(request: HttpRequest) -> User:
    """
    Return the authenticated user of the request.

    Application views are dispatched through the site access gate,
    which rejects anonymous users unless the view policy explicitly
    permits them. Views that access user data must use this accessor
    instead of ``request.user`` directly, which is typed as
    ``AbstractBaseUser | AnonymousUser``.

    Args:
        request: Incoming HTTP request.

    Returns:
        The authenticated user.
    """
    user = request.user
    assert not user.is_anonymous
    return cast("User", user)
