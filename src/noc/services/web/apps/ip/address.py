# ---------------------------------------------------------------------
# ip.address application
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Third-party modules
from django.http import HttpRequest

# NOC modules
from noc.core.i18n import t
from noc.ip.models.ipaddress import IPAddress
from noc.ip.models.prefixaccess import PrefixAccess
from noc.services.web.base.extmodelapplication import ExtModelApplication
from noc.services.web.base.mixins.state import StateMixin


class AddressApplication(StateMixin, ExtModelApplication):
    """
    Address application
    """

    title = t("app-title-address")
    model = IPAddress
    ignored_fields = ExtModelApplication.ignored_fields | {"prefix"}

    def can_create(self, user, obj):
        return PrefixAccess.user_can_change(user, obj.vrf, obj.afi, obj.prefix)

    def can_update(self, user, obj):
        return PrefixAccess.user_can_change(user, obj.vrf, obj.afi, obj.prefix)

    def can_delete(self, user, obj):
        return PrefixAccess.user_can_change(user, obj.vrf, obj.afi, obj.prefix)

    def queryset(self, request: HttpRequest, query=None):
        qs = super().queryset(request, query=query)
        return qs.filter(PrefixAccess.read_Q(request.user, field="address", table="ip_address"))
