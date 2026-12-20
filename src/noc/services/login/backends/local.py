# ---------------------------------------------------------------------
# Local Authentication backend
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.aaa.models.user import User
from noc.core.i18n import t

from .base import BaseAuthBackend


class LocalBackend(BaseAuthBackend):
    def authenticate(self, user: str | None = None, password: str | None = None, **kwargs) -> str:
        try:
            user = User.objects.get(username=user)
        except User.DoesNotExist as e:
            raise self.LoginError(t("msg-user-does-not-exists")) from e
        if not user.check_password(password):
            raise self.LoginError(t("msg-invalid-password"))
        if not user.can_login_now():
            raise self.LoginError(t("msg-user-account-is-blocked"))
        return user.username

    def change_credentials(self, user=None, old_password=None, new_password=None, **kwargs) -> None:
        try:
            user = User.objects.get(username=user)
        except User.DoesNotExist as e:
            raise self.LoginError(t("msg-user-does-not-exists")) from e
        if not user.check_password(old_password):
            raise self.LoginError(t("msg-invalid-password"))
        try:
            user.set_password(new_password)
        except ValueError as e:
            raise self.LoginError(str(e.args[0])) from e
