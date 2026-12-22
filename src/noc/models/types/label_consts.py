# ----------------------------------------------------------------------
# label constants
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

REGEX_LABEL_SCOPES = {
    "managedobject_name": ("sa.ManagedObject", "name"),
    "managedobject_address": ("sa.ManagedObject", "address"),
    "managedobject_description": ("sa.ManagedObject", "description"),
    "interface_name": ("inv.Interface", "name"),
    "interface_description": ("inv.Interface", "description"),
    "sensor_local_id": ("inv.Sensor", "local_id"),
}
VLANFILTER_LABEL_SCOPES = {
    "subinterface_tagged_vlans": ("inv.SubInterface", "tagged_vlans"),
    "subinterface_untagged_vlan": ("inv.SubInterface", "untagged_vlan"),
}
PREFIXFILTER_LABEL_SCOPES = {
    "managedobject_address": ("sa.ManagedObject", "address"),
    "subinterface_ipv4_addresses": ("inv.SubInterface", "ipv4_addresses"),
}
