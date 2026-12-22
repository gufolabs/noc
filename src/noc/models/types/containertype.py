# ---------------------------------------------------------------------
# ContainerType
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from enum import Enum


class ContainerType(Enum):
    """
    Container type.

    Attributes:
        NONE: Not a container.
        GROUP: Groupping element with no additional logic.
        LOST_AND_FOUND: Lost and found storage.
        LOCALITY: Inhabited locality.
        POP: Point of presence (of any level).
        RACK: Rack shelf.
        SANDBOX: Inventory sandbox.
        CHASSIS: Box chassis.
    """

    NONE = "none"
    GROUP = "group"
    LOST_AND_FOUND = "l&f"
    LOCALITY = "locality"
    POP = "pop"
    RACK = "rack"
    SANDBOX = "sandbox"
    CHASSIS = "chassis"

    def is_container(self) -> bool:
        """Check if object is container."""
        return self not in (ContainerType.NONE, ContainerType.CHASSIS)

    def is_group(self) -> bool:
        """Check if object is group."""
        return self == ContainerType.GROUP

    def is_lost_and_found(self) -> bool:
        """Check if object is lost and found storage."""
        return self == ContainerType.LOST_AND_FOUND

    def is_locality(self) -> bool:
        """Check if object is inhabited locality."""
        return self == ContainerType.LOCALITY

    def is_pop(self) -> bool:
        """Check if object is pop of any level."""
        return self == ContainerType.POP

    def is_rack(self) -> bool:
        """Check if object is rack shelf."""
        return self == ContainerType.RACK

    def is_sandbox(self) -> bool:
        """Check if object is group."""
        return self == ContainerType.SANDBOX

    def is_chassis(self) -> bool:
        """Check if object is chassis."""
        return self == ContainerType.CHASSIS
