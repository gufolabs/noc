# ----------------------------------------------------------------------
# Discovery test
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
import logging
import yaml
from collections import defaultdict
from types import SimpleNamespace
from typing import Any

# Third-party modules
import cachetools
import pytest
from bson import ObjectId
from gufo.blob.sync import open_blob

# NOC modules
from noc.config import config
from noc.core.log import PrefixLoggerAdapter
from noc.core.scheduler.job import Job
from noc.core.scheduler.scheduler import Scheduler
from noc.core.script.beef import Beef
from noc.core.script.loader import loader
from noc.core.script.scheme import BEEF
from noc.inv.models.discoveryid import DiscoveryID
from noc.inv.models.networksegment import NetworkSegment
from noc.inv.models.networksegmentprofile import NetworkSegmentProfile
from noc.inv.models.object import Object
from noc.inv.models.objectmodel import ContainerType, ObjectModel
from noc.main.models.pool import Pool
from noc.sa.models.administrativedomain import AdministrativeDomain
from noc.sa.models.managedobject import ManagedObject
from noc.sa.models.managedobjectprofile import ManagedObjectProfile
from noc.sa.models.profile import Profile
from noc.services.discovery.jobs.box.asset import AssetCheck
from noc.services.discovery.jobs.box.job import BoxDiscoveryJob

_root_ad_cache = {}
_root_segment_cache = {}
_ad_cache = {}
_segmentprofile_cache = {}
_segment_cache = {}
_pool_cache = {}
_profile_cache = {}
_managedobjectprofile_cache = {}
_service_cache = {}
_configs = {}  # mo -> config


class ServiceStub:
    def __init__(self, pool) -> None:
        self.pool = pool
        self.metrics = defaultdict(list)
        self.service_id = "stub"
        self.address = "127.0.0.1"
        self.port = 0

    def register_metrics(self, table, data):
        self.metrics[table] += data


class BeefCallWrapper:
    def __init__(self, obj: Any, name: str) -> None:
        self.name = name
        self.object = obj

    def __call__(self, **kwargs):
        script_name = f"{self.object.profile.name}.{self.name}"
        scls = loader.get_script(script_name)
        # Build credentials
        credentials = {
            "address": self.object.address,
            "cli_protocol": "beef",
            "beef_storage_url": self.object._beef_storage,
            "beef_path": self.object._beef_path,
            "access-preference": "CS",
            "snmp_ro": "public",
        }
        # Build version
        if self.object.vendor and self.object.platform and self.object.version:
            version = {
                "vendor": self.object.vendor.code,
                "platform": self.object.platform.name,
                "version": self.object.version.version,
            }
            if self.object.software_image:
                version["image"] = self.object.software_image
        else:
            version = None
        scr = scls(
            service=get_service(self.object.pool.name),
            credentials=credentials,
            capabilities=self.object.get_caps(),
            version=version,
            timeout=3600,
            name=script_name,
            args=kwargs,
        )
        return scr.run()


def get_discovery_configs():
    r = []
    paths = config.tests.beef_paths or []
    for n, url in enumerate(paths):
        pool_name = f"DP{n + 1:04d}"
        with open_blob(url) as blob:
            num = 0
            for key in blob.scan(""):
                if key != "test-discovery.yml":
                    continue
                data = yaml.safe_load(blob[key])
                # name = os.path.basename(os.path.dirname(path))
                m = num + 1
                address = f"10.{(m >> 16) & 0xFF}.{(m >> 8) & 0xFF}.{m & 0xFF}"
                r += [(key, address, pool_name, url, key, data)]
                num += 1
    return r


@cachetools.cached(_service_cache)
def get_service(pool):
    return ServiceStub(pool)


@cachetools.cached(_pool_cache)
def get_pool(name):
    pool = Pool(name=name)
    pool.save()
    return pool


@cachetools.cached(_root_ad_cache)
def get_root_ad():
    ad = AdministrativeDomain(name="Discovery Tests")
    ad.save()
    return ad


@cachetools.cached(_ad_cache)
def get_ad(name):
    ad = AdministrativeDomain(name=name, parent=get_root_ad())
    ad.save()
    return ad


@cachetools.cached(_segmentprofile_cache)
def get_segment_profile():
    nsp = NetworkSegmentProfile(name="discovery test")
    nsp.save()
    return nsp


@cachetools.cached(_root_segment_cache)
def get_root_segment():
    ns = NetworkSegment(name="Discovery Tests", profile=get_segment_profile())
    ns.save()
    return ns


@cachetools.cached(_segment_cache)
def get_segment(name):
    ns = NetworkSegment(name=name, parent=get_root_segment(), profile=get_segment_profile())
    ns.save()
    return ns


@cachetools.cached(_profile_cache)
def get_profile(name):
    return Profile.get_by_name(name)


@cachetools.cached(_managedobjectprofile_cache)
def get_managedobjectprofile():
    mop = ManagedObjectProfile(
        name="disovery tests",
        enable_box_discovery=True,
        enable_box_discovery_version=True,
        enable_box_discovery_caps=True,
        enable_box_discovery_id=True,
        enable_box_discovery_interface=True,
        cli_session_policy="D",  # Must be disabled, overrides BeefCaller
    )
    mop.save()
    return mop


def get_by_path(mo, path):
    """
    Return a config value by path or None.

    Args:
        mo: Managed object.
        path: Dot-separated path.

    Returns:
        The config value at the path, or None if any part is missing.
    """
    v = _configs[mo.id]
    for part in path.split("."):
        if part in v:
            v = v[part]
        else:
            return None
    return v


def get_discovery_object_name(x):
    if isinstance(x, tuple):
        return f"{x[2]}:{x[0]}"
    return None


@pytest.fixture(scope="module", params=get_discovery_configs(), ids=get_discovery_object_name)
def discovery_object(request: pytest.FixtureRequest) -> ManagedObject:
    name, _address, pool_name, beef_storage_url, beef_path, data = request.param
    beef = Beef.load(beef_storage_url, beef_path)
    mo = ManagedObject(
        name=name,
        is_managed=True,
        administrative_domain=get_ad(pool_name),
        segment=get_segment(pool_name),
        pool=get_pool(pool_name),
        profile=get_profile(beef.box.profile),
        object_profile=get_managedobjectprofile(),
        scheme=BEEF,
        address=name,
    )
    mo.save()
    # Store beef path
    mo._beef_storage = beef_storage_url  # type: ignore  # noqa: PGH003
    mo._beef_path = beef_path  # type: ignore  # noqa: PGH003
    # Shortcut scripts to beef
    mo.set_scripts_caller(BeefCallWrapper)
    _configs[mo.id] = data
    return mo


# @todo: Прогнать profile check, проверить совпадение профииля
# @todo: Прогнать капсы, сверить ожидаемые


def run_job(jcls, mo, checks):
    scheduler = Scheduler("discovery", pool=mo.pool.name, service=get_service(mo.pool))
    job_args = {Job.ATTR_ID: "fakeid", Job.ATTR_KEY: mo.id, "_checks": checks}
    job = jcls(scheduler, job_args)
    # Inject beef managed object
    job.dereference()
    job.object = mo
    # Run job
    job.handler()
    assert not job.problems


def test_box_basic(discovery_object: ManagedObject) -> None:
    run_job(BoxDiscoveryJob, discovery_object, ["version", "caps", "id", "interface"])


def test_get_generic_models(db_mongo: None) -> None:
    models = AssetCheck.get_generic_models()
    assert isinstance(models, list)


def make_asset_check() -> AssetCheck:
    """
    Create an AssetCheck instance bound to a stub job
    """
    job = SimpleNamespace(
        service=None,
        object=SimpleNamespace(id=ObjectId()),
        logger=PrefixLoggerAdapter(logging.getLogger("test"), ""),
        is_box=True,
        is_periodic=False,
    )
    return AssetCheck(job)


def test_get_lost_and_found_models(db_mongo: None) -> None:
    AssetCheck._lost_and_found_models_cache.clear()
    # Remove leftovers from previous runs (bypass on_delete handlers,
    # which require Postgres)
    ObjectModel._get_collection().delete_many({"name": "Test L&F Model"})
    m = ObjectModel(name="Test L&F Model", description="")
    m.container_type = ContainerType.LOST_AND_FOUND
    m.save()
    models = AssetCheck.get_lost_and_found_models()
    assert m.id in models
    # Keep the shared test database clean for future exact-count assertions
    ObjectModel._get_collection().delete_many({"name": "Test L&F Model"})


def test_get_lost_and_found(db_mongo: None) -> None:
    AssetCheck._lost_and_found_models_cache.clear()
    # Remove leftovers from previous runs (bypass on_delete handlers,
    # which require Postgres)
    for name in [
        "test-lf-dev",
        "test-lf-mid-lfs",
        "test-lf-mid-grp",
        "test-lf-root-grp",
        "test-lf-lfs",
    ]:
        Object._get_collection().delete_many({"name": name})
    for name in ["Test L&F", "Test L&F Group", "Test L&F Device"]:
        ObjectModel._get_collection().delete_many({"name": name})
    m_lf = ObjectModel(name="Test L&F", description="")
    m_lf.container_type = ContainerType.LOST_AND_FOUND
    m_lf.save()
    m_grp = ObjectModel(name="Test L&F Group", description="")
    m_grp.container_type = ContainerType.GROUP
    m_grp.save()
    m_dev = ObjectModel(name="Test L&F Device", description="")
    m_dev.save()

    # Hierarchy: root_grp -> mid_grp -> dev
    # Lost&Found objects are attached to mid_grp and to the root
    root_grp = Object(name="test-lf-root-grp", model=m_grp)
    root_grp.save()
    mid_grp = Object(name="test-lf-mid-grp", model=m_grp, parent=root_grp)
    mid_grp.save()
    dev = Object(name="test-lf-dev", model=m_dev, parent=mid_grp)
    dev.save()
    lf_mid = Object(name="test-lf-mid-lfs", model=m_lf, parent=mid_grp)
    lf_mid.save()
    lf_root = Object(name="test-lf-lfs", model=m_lf)
    lf_root.save()

    check = make_asset_check()
    # The closest Lost&Found wins
    lf = check.get_lost_and_found(dev)
    assert lf is not None
    assert lf.id == lf_mid.id
    # The instance cache is populated for every container on the path
    lf_grp = check._lost_and_found[mid_grp.id]
    assert lf_grp is not None
    assert lf_grp.id == lf_mid.id
    assert check._lost_and_found[root_grp.id] is None
    # Repeated lookups are served from the instance cache
    lf = check.get_lost_and_found(dev)
    assert lf is not None
    assert lf.id == lf_mid.id
    # A container must not be matched against its own Lost&Found child,
    # otherwise moving it there would create a parent cycle.
    # It must fall back to a root Lost&Found instead.
    # (The root object is not asserted by identity: the test database may
    # already contain a pre-existing root Lost&Found created by migrations)
    for o in (mid_grp, root_grp, None):
        lf = check.get_lost_and_found(o)
        assert lf is not None
        assert lf.id != lf_mid.id
        assert lf.parent is None
        assert lf.model.container_type == ContainerType.LOST_AND_FOUND


def test_version_vendor(discovery_object: ManagedObject) -> None:
    expected = get_by_path(discovery_object, "checks.version.vendor")
    if not expected:
        pytest.skip("vendor is not expected")
    vendor = discovery_object.vendor
    assert vendor is not None
    assert vendor.code == expected


def test_version_platform(discovery_object: ManagedObject) -> None:
    expected = get_by_path(discovery_object, "checks.version.platform")
    if not expected:
        pytest.skip("platform is not expected")
    assert discovery_object.platform
    assert discovery_object.platform.name == expected


def test_version_version(discovery_object: ManagedObject) -> None:
    expected = get_by_path(discovery_object, "checks.version.version")
    if not expected:
        pytest.skip("version is not expected")
    assert discovery_object.version
    assert discovery_object.version.version == expected


def test_capabilities(discovery_object) -> None:
    xcaps = get_by_path(discovery_object, "checks.caps")
    if not xcaps:
        pytest.skip("caps are not expected")
    caps = discovery_object.get_caps()
    for expected in xcaps:
        assert expected["name"] in caps
        assert caps[expected["name"]] == expected["value"]


def test_id_hostname(discovery_object: ManagedObject) -> None:
    expected = get_by_path(discovery_object, "checks.id.hostname")
    if not expected:
        pytest.skip("hostname is not expected")
    d = DiscoveryID.objects.filter(object=discovery_object.id).first()
    assert d
    assert d.hostname == expected


def test_id_macs(discovery_object: ManagedObject) -> None:
    xmacs = get_by_path(discovery_object, "checks.id.macs")
    if not xmacs:
        pytest.skip("macs are not expected")
    d = DiscoveryID.objects.filter(object=discovery_object.id).first()
    assert d
    for expected in xmacs:
        first = expected["first"]
        last = expected["last"]
        m = [x for x in d.chassis_mac if x.first_mac == first and x.last_mac == last]
        assert m
        mo = DiscoveryID.find_object(mac=first)
        assert mo
        assert mo.id == discovery_object.id
        mo = DiscoveryID.find_object(mac=last)
        assert mo
        assert mo.id == discovery_object.id
