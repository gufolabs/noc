# ----------------------------------------------------------------------
# Profile loader
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

"""
Profile loader.

Loads :class:`BaseProfile` subclasses from the ``adapters`` packages
(core and ``noc.custom``) using the generic Gufo Loader infrastructure.

Public keys are logical dotted profile names (e.g. ``"Cisco.IOS"``).
They are mapped to flat adapter module names (e.g. ``cisco__ios``) with
:func:`mangle_profile_name`. The mapping is not reversible, so
enumeration of logical names (``iter_profiles()``) still requires
importing profile modules.
"""

# Python modules
import importlib
import inspect
import logging
import re
import sys
import threading
from collections.abc import Iterable, Iterator
from importlib.resources import files
from pathlib import Path
from types import ModuleType

# Third-party modules
from gufo.loader import Loader, ModulePolicy

# NOC modules
from noc.config import config
from noc.core.log import PrefixLoggerAdapter

from .base import BaseProfile
from .names import mangle_profile_name

logger = logging.getLogger(__name__)

GENERIC_PROFILE = "Generic.Host"

# Flat adapter module names contain only lowercase letters, digits and "_"
_FLAT_MODULE_NAME_RE = re.compile(r"[a-z0-9_]+\Z")


def find_profile_class(module) -> type[BaseProfile] | None:
    """
    Return the BaseProfile subclass defined in the given module, or None.
    A module must contain exactly one such class to be a valid adapter profile.
    """
    found = [
        o
        for o in vars(module).values()
        if (
            isinstance(o, type)
            and issubclass(o, BaseProfile)
            and o is not BaseProfile
            and o.__module__ == module.__name__
        )
    ]
    if len(found) != 1:
        return None
    return found[0]


def iter_adapter_dirs() -> Iterator[tuple[Path, str]]:
    """
    Iterate over adapter directories across all customized paths.

    Yields:
        Tuples of (adapter directory, base package name, "noc" or "noc.custom").
    """
    for base in config.get_customized_paths(prefer_custom=True):
        root = Path(base or str(files("noc"))) / "adapters"
        if not root.is_dir():
            continue
        base_name = "noc.custom" if base else "noc"
        for d in sorted(root.iterdir()):
            if d.is_dir() and (d / "profile.py").is_file():
                yield d, base_name


class ProfileLoader(Loader[type[BaseProfile]]):
    """
    Load BaseProfile subclasses from the ``adapters`` packages.

    Plugin packages are ``noc.custom.adapters`` (when configured,
    preferred) and ``noc.adapters``. The plugin base packages are
    resolved once at construction time; tests that switch the custom
    path at runtime must build a fresh ``ProfileLoader`` instance.

    Public keys are logical dotted profile names. Module names (flat
    ``<flat>/profile.py`` layout) are never exposed by
    ``get_profile()``. Since ``encode_key()`` is idempotent on module
    names, the generic ``keys()``/``values()``/``items()`` surface
    operates with flat module names.
    """

    def __init__(self) -> None:
        super().__init__(
            bases=list(config.iter_customized_bases("noc.adapters", prefer_custom=True)),
            # Module policy is relaxed because profile classes are defined
            # in the "profile" submodule, not in the package __init__;
            # the origin-module check is enforced in iter_members()
            module_policy=ModulePolicy.RELAXED,
        )
        self.logger = PrefixLoggerAdapter(logger, "profile")
        self.all_profiles: set[str] = set()
        self._missing: set[str] = set()  # Negative cache of absent profiles
        self._initialized: set[type[BaseProfile]] = set()
        self._state_lock = threading.RLock()

    def encode_key(self, name: str) -> str:
        """
        Map a public key (logical profile name) to a flat module name.

        Names that already are flat module names pass through unchanged,
        keeping the mapping idempotent on module names as required by
        the Gufo Loader key-mapping contract.

        Args:
            name: Public key, e.g. "Cisco.IOS".

        Returns:
            Flat adapter module name, e.g. "cisco__ios".
        """
        if _FLAT_MODULE_NAME_RE.fullmatch(name):
            return name
        return mangle_profile_name(name)

    def iter_members(self, module: ModuleType) -> Iterable[tuple[str, object]]:
        """
        Discover profile classes in the adapter package's profile submodule.

        Args:
            module: Imported adapter package (e.g. noc.adapters.cisco__ios).

        Yields:
            (name, class) tuples for classes defined in the package's
            ``profile.py`` submodule.
        """
        module_name = f"{module.__name__}.profile"
        try:
            profile_mod = importlib.import_module(module_name)
        except ImportError as e:
            logger.error("Failed to load profile module %s: %s", module_name, e)
            return
        for n, o in inspect.getmembers(profile_mod):
            if n.startswith("__") and n.endswith("__"):
                continue
            # Only classes defined in the profile module itself
            if getattr(o, "__module__", None) != profile_mod.__name__:
                continue
            yield n, o

    def get_profile(self, name) -> type[BaseProfile] | None:
        """
        Load profile and return BaseProfile class.
        Returns None when no profile found or loading error occured
        """
        with self._state_lock:
            if name in self._missing:
                return None
            if not self.is_valid_name(name):
                self.logger.error("Invalid profile name")
                return None
        self.logger.info("Loading profile %s", name)
        kls = self.get(name)
        with self._state_lock:
            if kls is None:
                self.logger.error(
                    "Profile %s not found. Custom adapters must use the flat "
                    "layout adapters/<flat>; see the release notes for the "
                    "migration guide.",
                    name,
                )
                self._missing.add(name)
                return None
            if kls not in self._initialized:
                kls.initialize()
                self._initialized.add(kls)
            return kls

    def is_valid_name(self, name) -> bool:
        return ".." not in name

    def reload(self) -> None:
        """
        Reset profile cache and release all modules
        """
        with self._state_lock:
            self.logger.info("Reloading profiles")
            # Gufo Loader item cache (module name -> class)
            for kls in self._classes.values():
                self.logger.debug("Reload profile %s", kls.name)
                importlib.reload(sys.modules[kls.__module__])
            self._classes.clear()
            self._missing.clear()
            self._initialized.clear()
            self.all_profiles = set()

    def find_profiles(self) -> None:
        """
        Scan all available profiles.

        Imports each adapter's profile module and reads the profile class
        name. A failing adapter is logged and skipped.
        """
        ns = set()
        for d, base_name in iter_adapter_dirs():
            module_name = f"{base_name}.adapters.{d.name}.profile"
            try:
                module = importlib.import_module(module_name)
            except ImportError as e:
                self.logger.error("Error importing adapter %s: %s", module_name, e)
                continue
            kls = find_profile_class(module)
            if kls is None or not kls.name:
                self.logger.error("No profile class with a name in %s", module_name)
                continue
            ns.add(kls.name)
        with self._state_lock:
            self.all_profiles = ns

    def iter_profiles(self) -> Iterator[str]:
        """
        Returns all available profile names
        """
        if not self.all_profiles:
            self.find_profiles()
        yield from sorted(self.all_profiles)

    def has_profile(self, name) -> bool:
        """
        Check profile is exists
        """
        if not self.all_profiles:
            self.find_profiles()
        return name in self.all_profiles

    def choices(self):
        return [(p, p) for p in self.iter_profiles()]


# Create singleton object
loader = ProfileLoader()
