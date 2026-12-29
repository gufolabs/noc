# ---------------------------------------------------------------------
# main.userprofile application
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Any

# Third-party modules
from django.http import HttpRequest

# NOC modules
from noc.core.adapters.base import DictParameter, ListOfParameter, ModelParameter, StringParameter
from noc.core.i18n import t
from noc.models.notificationgroup import USER_NOTIFICATION_METHOD_CHOICES, NotificationGroup
from noc.models.timepattern import TimePattern
from noc.models.usercontact import UserContact
from noc.services.web.base.extapplication import ExtApplication, PermitLogged, api
from noc.services.web.base.user import logged_user


class UserProfileApplication(ExtApplication):
    """
    main.userprofile application
    """

    title = t("app-title-userprofile")
    implied_permissions = {"launch": ["main:timepattern:lookup"]}

    @api.get("^$", access=PermitLogged())
    def api_get(self, request: HttpRequest) -> dict[str, Any]:
        user = logged_user(request)
        contacts = [
            {
                "time_pattern": c.time_pattern.id,
                "time_pattern__label": c.time_pattern.name,
                "notification_method": c.notification_method,
                "params": c.params,
            }
            for c in UserContact.objects.filter(user=user)
        ]
        subscription_settings = []
        for g in NotificationGroup.get_groups_by_user(user):
            ss = {
                "notification_group": str(g.id),
                "notification_group__label": g.name,
                "user_policy": "A",
                "time_pattern": None,
                "supress": False,
                "preferred_method": None,
                "expired_at": None,
                "title_tag": None,
                "message_types": [t["message_type"] for t in g.message_types or []],
            }
            uc = NotificationGroup.get_user_settings(g, user)
            if not uc:
                subscription_settings.append(ss)
                continue
            if uc.time_pattern:
                ss |= {
                    "time_pattern": uc.time_pattern.id,
                    "time_pattern__label": uc.time_pattern.name,
                }
            if uc.method:
                ss |= {"preferred_method": uc.method, "preferred_method__label": uc.method}
            ss.update(
                {
                    "user_policy": uc.policy,
                    "supress": uc.suppress,
                    "expired_at": uc.expired_at,
                    "title_tag": uc.title_tag,
                }
            )
            subscription_settings.append(ss)
        return {
            "username": user.username,
            "name": (" ".join(x for x in (user.first_name, user.last_name) if x)).strip(),
            "email": user.email,
            "contacts": contacts,
            "groups": [g.name for g in user.groups.all().order_by("name")],
            "subscription_settings": subscription_settings,
        }

    @api.post(
        "^$",
        access=PermitLogged(),
        validate={
            "contacts": ListOfParameter(
                element=DictParameter(
                    attrs={
                        "time_pattern": ModelParameter(TimePattern),
                        "notification_method": StringParameter(
                            choices=[x[0] for x in USER_NOTIFICATION_METHOD_CHOICES]
                        ),
                        "params": StringParameter(),
                    }
                )
            ),
        },
    )
    def api_save(self, request: HttpRequest, contacts) -> bool:
        user = request.user
        # Setup contacts
        UserContact.objects.filter(user=user).delete()
        for c in contacts:
            UserContact(
                user=user,
                time_pattern=c["time_pattern"],
                notification_method=c["notification_method"],
                params=c["params"],
            ).save()
        return True
