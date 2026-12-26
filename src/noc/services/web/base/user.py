# ---------------------------------------------------------------------
# Web user utilities
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import cast

# Third-party modules
from django.http import HttpRequest

# NOC modules
from noc.models.user import User


def logged_user(request: HttpRequest) -> User:
    """
    Return the authenticated user of the request.

    NOC is fronted by an authenticating proxy: every request carries the
    ``REMOTE_USER`` header, which ``noc.core.middleware.remoteuser``
    resolves into a :class:`~noc.models.user.User` instance stored on
    ``request.user``. Anonymous access is not permitted, so the request
    user is always a logged-in user, regardless of Django's default
    ``HttpRequest.user`` annotation.

    Args:
        request: Incoming HTTP request.

    Returns:
        The authenticated user.
    """
    return cast("User", request.user)
