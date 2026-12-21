# ----------------------------------------------------------------------
# project card
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules
from noc.models.asn import AS
from noc.models.asset import ASSet
from noc.models.dnszone import DNSZone
from noc.models.interface import Interface
from noc.models.ipaddress import IPAddress
from noc.models.managedobject import ManagedObject
from noc.models.peer import Peer
from noc.models.phonenumber import PhoneNumber
from noc.models.phonerange import PhoneRange
from noc.models.prefix import Prefix
from noc.models.project import Project
from noc.models.subinterface import SubInterface
from noc.models.subscriber import Subscriber
from noc.models.supplier import Supplier
from noc.models.vlan import VLAN
from noc.models.vpn import VPN
from noc.models.vrf import VRF

from .base import BaseCard


class ProjectCard(BaseCard):
    name = "project"
    default_template_name = "project"
    model = Project

    def get_data(self):
        # Get project's VRFs
        vrfs = list(VRF.objects.filter(project=self.object).order_by("name"))
        # Get project's Prefixes
        prefixes = list(Prefix.objects.filter(project=self.object).order_by("prefix"))
        # Get project's addresses
        addresses = list(IPAddress.objects.filter(project=self.object).order_by("address"))
        # Get project's DNS zones
        dns_zones = list(DNSZone.objects.filter(project=self.object).order_by("name"))
        # Get project's managed objects
        managed_objects = list(ManagedObject.objects.filter(project=self.object).order_by("name"))
        # Get project's interfaces
        interfaces = list(Interface.objects.filter(project=self.object).order_by("name"))
        # Get project's subinterfaces
        sub_interfaces = list(SubInterface.objects.filter(project=self.object).order_by("name"))
        # Get project's ASes
        ases = list(AS.objects.filter(project=self.object).order_by("as_name"))
        # Get project's as-sets
        assets = list(ASSet.objects.filter(project=self.object).order_by("name"))
        # Get project's peers
        peers = list(Peer.objects.filter(project=self.object).order_by("profile"))
        # Get project's phone numbers
        phonenumbers = list(PhoneNumber.objects.filter(project=self.object).order_by("number"))
        # Get project'a phone ranges
        phoneranges = list(PhoneRange.objects.filter(project=self.object).order_by("name"))
        # Get project's phone numbers
        vpns = list(VPN.objects.filter(project=self.object).order_by("name"))
        # Get project'a phone ranges
        vlans = list(VLAN.objects.filter(project=self.object).order_by("id"))
        # Get project's subscribers
        subscribers = list(Subscriber.objects.filter(project=self.object).order_by("id"))
        # Get project's supplier
        suppliers = list(Supplier.objects.filter(project=self.object).order_by("id"))
        return {
            "object": self.object,
            "vrfs": vrfs,
            "prefixes": prefixes,
            "addresses": addresses,
            "dns_zones": dns_zones,
            "managed_objects": managed_objects,
            "interfaces": interfaces,
            "sub_interfaces": sub_interfaces,
            "ases": ases,
            "assets": assets,
            "peers": peers,
            "phonenumbers": phonenumbers,
            "phoneranges": phoneranges,
            "subscribers": subscribers,
            "suppliers": suppliers,
            "vpns": vpns,
            "vlans": vlans,
        }
