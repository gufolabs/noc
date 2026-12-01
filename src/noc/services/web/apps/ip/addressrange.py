# ---------------------------------------------------------------------
# ip.addressrange application
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.core.comp import smart_text
from noc.core.i18n import t
from noc.core.ip import IP
from noc.core.validators import is_fqdn, is_ipv4, is_ipv6
from noc.ip.models.addressrange import AddressRange
from noc.services.web.base.extmodelapplication import ExtModelApplication


class AddressRangeApplication(ExtModelApplication):
    """
    AddressRanges application
    """

    title = t("app-title-addressrange")
    menu = [t("app-group-setup"), t("nav-addressrange")]
    model = AddressRange
    query_fields = ["name__icontains", "description__icontains"]

    def clean(self, data):
        data = super().clean(data)
        afi = data["afi"]
        from_address = data["from_address"]
        to_address = data["to_address"]
        # Check AFI
        address_validator = is_ipv4 if afi == "4" else is_ipv6
        if not address_validator(from_address):
            msg = f"Invalid IPv{afi} 'From Address'"
            raise ValueError(msg)
        if not address_validator(to_address):
            msg = f"Invalid IPv{afi} 'To Address'"
            raise ValueError(msg)
        # Check from address not greater than to address
        if IP.prefix(from_address) > IP.prefix(to_address):
            msg = "'To Address' must be greater or equal than 'From Address'"
            raise ValueError(msg)
        # Check for valid "action" combination
        if "fqdn_template" in data and data["fqdn_template"] and data["action"] != "G":
            msg = "'FQDN Template' must be clean for selected 'Action'"
            raise ValueError(msg)
        if "reverse_nses" in data and data["reverse_nses"] and data["action"] != "D":
            msg = "'Reverse NSes' must be clean for selected 'Action'"
            raise ValueError(msg)
        # Set range as locked for "G" and "D" actions
        if data["action"] != "N":
            data["is_locked"] = True
        # @todo: check FQDN template
        # Check reverse_nses is a list of FQDNs or IPs
        if data.get("reverse_nses"):
            reverse_nses = data["reverse_nses"]
            for ns in reverse_nses.split(","):
                ns = ns.strip()
                if not is_ipv4(ns) and not is_ipv6(ns) and not is_fqdn(ns):
                    msg = f"{ns} is invalid nameserver"
                    raise ValueError(msg)
        # Check no locked range overlaps another locked range
        if data["is_locked"]:
            r = [
                r
                for r in AddressRange.get_overlapping_ranges(
                    data["vrf"], data["afi"], data["from_address"], data["to_address"]
                )
                if r.is_locked is True and r.name != data["name"]
            ]
            if r:
                msg = f"Locked range overlaps with ahother locked range: {smart_text(r[0])}"
                raise ValueError(msg)
        return data
