# ---------------------------------------------------------------------
# AddressRange model
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Future imports
from __future__ import annotations

# Python modules
from collections.abc import Iterator
from typing import ClassVar

# Third-party modules
from django.contrib.postgres.fields import ArrayField
from django.db import models
from django.template import Context, Template

# NOC modules
from noc.config import config
from noc.core.change.decorator import change
from noc.core.i18n import t
from noc.core.ip import IP
from noc.core.model.base import NOCModel
from noc.core.model.fields import CIDRField
from noc.core.model.mixins.by_id.model import ModelByIdMixin
from noc.core.model.mixins.label import LabelMixin
from noc.core.model.mixins.model_id.base import ModelIdMixin
from noc.core.validators import check_ipv4, check_ipv6

from .types.afi import AFI_CHOICES
from .vrf import VRF


@change
class AddressRange(ModelIdMixin, ModelByIdMixin, NOCModel, LabelMixin):
    """
    Attributes:
        is_locked: Check to deny address creation or editing within the range
        fqdn_template: Template to generate FQDNs when 'Action' set to 'Generate FQDNs'
        reverse_nses: Comma-separated list of NSes to partial reverse zone delegation when 'Action' set to 'Partial reverse zone delegation
        tt: Ticket #
        allocated_till: VRF temporary allocated till the date
        name: Name
        is_active: Is Active
        afi: Address Family
        from_address: From Address
        to_address: To address
        description: Description
        action: Action
        vrf: VRF
    """

    class Meta:
        db_table = "addressrange"
        app_label = "ip"
        unique_together = [("vrf", "afi", "from_address", "to_address")]

    _model_id = "ip.AddressRange"
    enable_setting: ClassVar[str | None] = "enable_ipaddressrange"

    name = models.CharField(max_length=64, unique=True)
    is_active = models.BooleanField(default=True)
    vrf = models.ForeignKey(VRF, on_delete=models.CASCADE)
    afi = models.CharField(max_length=1, choices=AFI_CHOICES)
    from_address = CIDRField()
    to_address = CIDRField()
    description = models.TextField(blank=True, null=True)
    is_locked = models.BooleanField(
        default=False,
    )
    action = models.CharField(
        max_length=1,
        choices=[
            ("N", t("choice-do-nothing")),
            ("G", t("choice-generate-fqdns")),
            ("D", t("choice-partial-reverse-zone-delegation")),
        ],
        default="N",
    )
    fqdn_template = models.CharField(
        max_length=255,
        null=True,
        blank=True,
    )
    reverse_nses = models.CharField(
        max_length=255,
        null=True,
        blank=True,
    )
    # Labels
    labels = ArrayField(models.CharField(max_length=250), blank=True, null=True, default=list)
    effective_labels = ArrayField(
        models.CharField(max_length=250), blank=True, null=True, default=list
    )
    tt = models.IntegerField(blank=True, null=True)
    allocated_till = models.DateField(
        null=True,
        blank=True,
    )

    def __str__(self) -> str:
        return f"{self.vrf.name} (IPv{self.afi}): {self.from_address} -- {self.to_address}"

    def iter_changed_datastream(self, changed_fields=None) -> Iterator[tuple[str, int]]:
        if not config.datastream.enable_dnszone:
            return

        from .dnszone import DNSZone

        if self.action == "D":
            zone = DNSZone.get_reverse_for_address(self.from_address)
            if zone:
                yield "dnszone", zone.id

    def clean(self) -> None:
        """
        Field validation
        """
        super().clean()
        # Check prefix is of AFI type
        if self.afi == "4":
            check_ipv4(self.from_address)
            check_ipv4(self.to_address)
        elif self.afi == "6":
            check_ipv6(self.from_address)
            check_ipv6(self.to_address)

    def save(self, *args, **kwargs) -> None:
        def generate_fqdns() -> None:
            # Prepare FQDN template
            t = Template(self.fqdn_template or "")
            # Sync FQDNs
            sn = 0
            for ip in self.addresses:
                # Generage FQDN
                vars = {"afi": self.afi, "vrf": self.vrf, "range": self, "n": sn}
                sn += 1
                if self.afi == "4":
                    i = ip.address.split(".")
                    vars["ip"] = i  # ip.0 .. ip.3
                    # ip1, ip2, ip3, ip4 for backward compatibility
                    for n, i in enumerate(i):  # noqa: B020 - Intentional shadowing
                        vars[f"ip{int(n + 1)}"] = i
                elif self.afi == "6":
                    vars["ip"] = ip.digits  # ip.0 .. ip.31
                fqdn = t.render(Context(vars))
                description = f"Generated by address range '{self.name}'"
                # Create or update address record when necessary
                a, created = IPAddress.objects.get_or_create(
                    vrf=self.vrf, afi=self.afi, address=ip.address
                )
                if created:
                    a.fqdn = fqdn
                    a.description = description
                    a.save()
                elif a.fqdn != fqdn or a.description != a.description:
                    a.fqdn = fqdn
                    a.description = description
                    a.save()

        created = self.id is None
        if not created:
            # Get old values
            old = AddressRange.objects.get(id=self.id)
        super().save(*args, **kwargs)
        if created:
            # New
            if self.action == "G":
                generate_fqdns()
        elif old.action == "G" and self.action != "G":
            # Drop all auto-generated IPs
            IPAddress.objects.filter(
                vrf=self.vrf,
                afi=self.afi,
                address__gte=self.from_address,
                address__lte=self.to_address,
            ).delete()
        elif old.action != "G" and self.action == "G":
            # Generate IPs
            generate_fqdns()
        elif self.action == "G":
            # Check for boundaries change
            if IP.prefix(old.from_address) < IP.prefix(self.from_address):
                # Lower boundary raised up. Clean up addresses falled out of range
                IPAddress.objects.filter(
                    vrf=self.vrf,
                    afi=self.afi,
                    address__gte=old.from_address,
                    address__lt=self.to_address,
                ).delete()
            if IP.prefix(old.to_address) > IP.prefix(self.to_address):
                # Upper boundary is lowered. Clean up addressess falled out of range
                IPAddress.objects.filter(
                    vrf=self.vrf,
                    afi=self.afi,
                    address__gt=self.to_address,
                    address__lte=old.to_address,
                ).delete()
                # Finally recheck FQDNs
            generate_fqdns()

    @property
    def short_description(self):
        """
        First line of description
        """
        if self.description:
            return self.description.split("\n", 1)[0].strip()
        return ""

    @property
    def addresses(self):
        """
        Generator returning all addresses in range
        """
        return IP.prefix(self.from_address).iter_address(until=IP.prefix(self.to_address))

    @classmethod
    def get_overlapping_ranges(cls, vrf, afi, from_address, to_address):
        """
        Returns a list of overlapping ranges
        """
        return AddressRange.objects.raw(
            """
            SELECT *
            FROM addressrange
            WHERE
                    vrf_id=%(vrf)s
                AND afi=%(afi)s
                AND is_active
                AND (
                        from_address BETWEEN %(from_address)s AND %(to_address)s
                    OR  to_address BETWEEN %(from_address)s AND %(to_address)s
                    OR  %(from_address)s BETWEEN from_address AND to_address
                    OR  %(to_address)s BETWEEN from_address AND to_address
                )
        """,
            {"vrf": vrf.id, "afi": afi, "from_address": from_address, "to_address": to_address},
        )

    @property
    def overlapping_ranges(self):
        """
        Returns a queryset with overlapped ranges
        """
        return self.get_overlapping_ranges(self.vrf, self.afi, self.from_address, self.to_address)

    @classmethod
    def address_is_locked(cls, vrf, afi, address) -> bool:
        """
        Check wrether address is locked by any range
        """
        return AddressRange.objects.filter(
            vrf=vrf,
            afi=afi,
            is_locked=True,
            is_active=True,
            from_address__lte=address,
            to_address__gte=address,
        ).exists()


# Avoid circular references
from .ipaddress import IPAddress
