# ----------------------------------------------------------------------
# Abstract script interfaces (compatibility re-exports)
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------
"""
Compatibility module: parameter classes moved to
``noc.core.interface.parameter``. Kept so that scripts and web
applications importing from ``noc.sa.interfaces.base`` keep working
until they are migrated to the new import path.
"""

# NOC modules
from noc.core.interface.error import InterfaceTypeError
from noc.core.interface.parameter import (
    OBJECT_ID,
    ASNParameter,
    BooleanParameter,
    ColorParameter,
    DateTimeParameter,
    DictListParameter,
    DictParameter,
    DiscriminatorParameter,
    DocFieldMap,
    DocumentParameter,
    EmbeddedDocumentParameter,
    FloatParameter,
    GeoPointParameter,
    InstanceOfParameter,
    IntEnumParameter,
    InterfaceNameParameter,
    IntParameter,
    IPParameter,
    IPv4Parameter,
    IPv4PrefixParameter,
    IPv6Parameter,
    IPv6PrefixParameter,
    LabelListParameter,
    LabelParameter,
    ListOfParameter,
    ListParameter,
    MACAddressParameter,
    ModelParameter,
    NoneParameter,
    ObjectIdParameter,
    OIDParameter,
    ORParameter,
    PrefixParameter,
    RDParameter,
    REParameter,
    REStringParameter,
    StringListParameter,
    StringParameter,
    SubclassOfParameter,
    TagsParameter,
    UnicodeParameter,
    VLANIDMapParameter,
    VLANIDParameter,
    VLANStackParameter,
)
from noc.core.interface.parameter import (
    BaseParameter as Parameter,
)

__all__ = [
    "OBJECT_ID",
    "ASNParameter",
    "BooleanParameter",
    "ColorParameter",
    "DateTimeParameter",
    "DictListParameter",
    "DictParameter",
    "DiscriminatorParameter",
    "DocFieldMap",
    "DocumentParameter",
    "EmbeddedDocumentParameter",
    "FloatParameter",
    "GeoPointParameter",
    "IPParameter",
    "IPv4Parameter",
    "IPv4PrefixParameter",
    "IPv6Parameter",
    "IPv6PrefixParameter",
    "InstanceOfParameter",
    "IntEnumParameter",
    "IntParameter",
    "InterfaceNameParameter",
    "InterfaceTypeError",
    "LabelListParameter",
    "LabelParameter",
    "ListOfParameter",
    "ListParameter",
    "MACAddressParameter",
    "ModelParameter",
    "NoneParameter",
    "OIDParameter",
    "ORParameter",
    "ObjectIdParameter",
    "Parameter",
    "PrefixParameter",
    "RDParameter",
    "REParameter",
    "REStringParameter",
    "StringListParameter",
    "StringParameter",
    "SubclassOfParameter",
    "TagsParameter",
    "UnicodeParameter",
    "VLANIDMapParameter",
    "VLANIDParameter",
    "VLANStackParameter",
]
