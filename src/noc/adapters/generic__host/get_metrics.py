# ---------------------------------------------------------------------
# Generic.Host.get_metrics
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import itertools
import operator
import re
import time
from collections import defaultdict
from collections.abc import Callable, Iterator
from dataclasses import dataclass
from pathlib import Path
from typing import Any, cast

# Third-party modules
import orjson

# NOC modules
from noc.config import config
from noc.core.adapters.get_metrics import GetMetrics, IGetMetrics
from noc.core.mib import mib
from noc.core.models.cfgmetrics import MetricCollectorConfig
from noc.core.perf import metrics as noc_metrics
from noc.core.profile.names import mangle_profile_name
from noc.core.script.base import BaseScript
from noc.core.script.oidrules.bool import BooleanRule
from noc.core.script.oidrules.capindex import CapabilityIndexRule
from noc.core.script.oidrules.caplist import CapabilityListRule
from noc.core.script.oidrules.caps import CapabilityRule
from noc.core.script.oidrules.counter import CounterRule
from noc.core.script.oidrules.hires import HiresRule
from noc.core.script.oidrules.ifindex import InterfaceRule
from noc.core.script.oidrules.loader import load_rule, with_resolver
from noc.core.script.oidrules.match import MatcherRule
from noc.core.script.oidrules.oid import OIDRule
from noc.core.script.oidrules.oids import OIDsRule

NS = 1000_000_000.0
SNMP_OVERLOAD_VALUE = 0xFFFFFFFFFFFFFFFF  # 18446744073709551615 for 64-bit counter


class MetricConfig:
    __slots__ = (
        "id",
        "ifindex",
        "labels",
        "metric",
        "oid",
        "service",
    )

    def __init__(
        self,
        id,
        metric,
        labels=None,
        oid=None,
        ifindex=None,
        service=None,
    ) -> None:
        self.id: int = id
        self.metric: str = metric
        self.labels: list[str] = labels
        self.oid: str = oid
        self.ifindex: int = ifindex
        self.service: int = service

    def __repr__(self) -> str:
        return f"<MetricConfig #{self.id} {self.metric}>"


@dataclass(frozen=True)
class ProfileMetricConfig:
    """
    Config for SNMP Collected metrics, supported on profile.
    """

    __slots__ = ("metric", "oid", "scale", "sla_types", "units")
    metric: str
    oid: str
    sla_types: list[str]
    scale: int
    units: str


class BatchConfig:
    __slots__ = ("id", "labels", "metric", "scale", "service", "type", "units")

    def __init__(self, id, metric, labels, type, scale, units, service=None) -> None:
        self.id: int = id
        self.metric: str = metric
        self.labels: list[str] = labels
        self.type: str = type
        self.scale = scale
        self.units = units
        self.service = service


# Internal sequence number for @metrics decorator ordering
_mt_seq = itertools.count(0)


def metrics(
    metrics, has_script=None, has_capability=None, matcher=None, access=None, volatile: bool = True
):
    """
    Decorator to use inside get_metrics script to denote functions
    which can return set of metrics

    @metrics(["Metric Type1", "Metric Type2"])
    def get_custom_metrics(self, metrics):
        ...
        self.set_metric(...)
        ...

    NB: set_metric() function applies metrics to local context.
    @metrics decorator maps requested and applicable metrics to global result
    Handler accepts *metrics* parameter containing list of MetricConfig
    applicable to its types
    Args:
        metrics: string or list of metric type names
        has_script: Match only if object has script
        has_capability: Match only if object has capability
        matcher: Match only if object fits to matcher
        access: Required access. Should be
            * S - for SNMP-only
            * C - for CLI-only
            * None - always match
        volatile: True - Function call results may be changed over time
            False - Function call results are persistent.
            Function may be called only once
    """

    def wrapper(f):
        f.mt_seq = next(_mt_seq)
        f.mt_metrics = metrics
        f.mt_has_script = has_script
        f.mt_has_capability = has_capability
        f.mt_matcher = matcher
        f.mt_access = access
        f.mt_volatile = volatile
        return f

    if isinstance(metrics, str):
        metrics = [metrics]
    assert isinstance(metrics, list), "metrics must be string or list"
    return wrapper


class MetricScriptBase(type):
    """
    get_metrics metaclass. Performs @metrics decorator processing
    """

    def __new__(
        mcs: type[MetricScriptBase],
        name: str,
        bases: tuple[type[Any], ...],
        attrs: dict[str, Any],
    ) -> type[Script]:  # type: ignore[return-value]
        m = cast("type[Script]", type.__new__(mcs, name, bases, attrs))
        # Inject metric_type -> [handler] mappings
        m._mt_map = defaultdict(list)
        # Get @metrics handlers
        for h in sorted(
            (getattr(m, n) for n in dir(m) if hasattr(getattr(m, n), "mt_seq")),
            key=operator.attrgetter("mt_seq"),
            reverse=True,
        ):
            for mt in h.mt_metrics:
                m._mt_map[mt].append(h)
        # Install oid rules
        # Instantiate from base class' OID_RULES
        parent_rules = getattr(bases[0], "_oid_rules", None)
        if parent_rules:
            m._oid_rules = parent_rules.copy()
        else:
            m._oid_rules = {}
        # Append own rules from OID_RULES
        m._oid_rules.update({r.name: r for r in m.OID_RULES})
        # Load snmp_metrics/*.json
        with with_resolver(m.get_oid_rule):
            mcs.apply_snmp_rules(m)
        return m

    @classmethod
    def apply_snmp_rules(mcs, script) -> None:
        """
        Initialize SNMP rules from JSON
        Args:
            script: Script class
        """

        pp = script.name.rsplit(".", 1)[0]
        if pp == "Generic.Host":
            resources = itertools.chain(
                mcs.iter_snmp_metric_resources("Generic.Host"),
                mcs.iter_snmp_metric_resources("Generic.Host", custom=True),
            )
        else:
            # Keep the existing precedence: custom profile, built-in profile,
            # custom Generic, then built-in Generic.
            resources = itertools.chain(
                mcs.iter_snmp_metric_resources(pp, custom=True),
                mcs.iter_snmp_metric_resources(pp),
                mcs.iter_snmp_metric_resources("Generic.Host", custom=True),
                mcs.iter_snmp_metric_resources("Generic.Host"),
            )
        for resource in resources:
            for json_file in mcs.iter_json_resources(resource):
                mcs.apply_snmp_rules_from_json(script, json_file)

    @staticmethod
    def iter_snmp_metric_resources(*profile: str, custom: bool = False) -> Iterator[Path]:
        """Yield the SNMP metric resource directory for a profile, if present."""
        if custom:
            if not config.path.custom_path:
                return
            root = Path(config.path.custom_path)
        else:
            root = config.noc_base
        resource = root.joinpath("adapters", mangle_profile_name(".".join(profile)), "snmp_metrics")
        if resource.is_dir():
            yield resource

    @classmethod
    def iter_json_resources(mcs, resource: Path) -> Iterator[Path]:
        """Recursively yield JSON files from a resource directory."""
        for entry in resource.iterdir():
            if entry.is_dir():
                yield from mcs.iter_json_resources(entry)
            elif entry.is_file() and entry.name.endswith(".json"):
                yield entry

    @classmethod
    def apply_snmp_rules_from_json(mcs, script, path: Path) -> None:
        data = path.read_text(encoding="utf-8")
        try:
            data = orjson.loads(data)
        except ValueError as e:
            msg = f"Failed to parse file '{path}': {e}"
            raise ValueError(msg) from e
        if not isinstance(data, dict):
            msg = f"Error in file '{path}': Must be defined as object"
            raise ValueError(msg)
        if "$metric" not in data:
            msg = "$metric key is required"
            raise ValueError(msg)
        script._mt_map[data["$metric"]].append(
            mcs.get_snmp_handler(script, data["$metric"], load_rule(data))
        )

    @classmethod
    def get_snmp_handler(mcs, script, metric, rule):
        """
        Generate SNMP handler for @metrics
        """

        def f(self, metrics) -> None:
            self.schedule_snmp_oids(rule, metric, metrics)

        fn = mcs.get_snmp_handler_name(metric)
        f.mt_has_script = None
        f.mt_has_capability = "SNMP"
        f.mt_matcher = None
        f.mt_access = "S"
        f.mt_volatile = False
        setattr(script, fn, f)
        ff = getattr(script, fn)
        ff.__name__ = fn
        ff.__qualname__ = f"{script.__name__}.{fn}"
        return ff

    rx_mt_name = re.compile("[^a-z0-9]+")

    @classmethod
    def get_snmp_handler_name(mcs, metric) -> str:
        """
        Generate python function name
        """
        return f"get_snmp_json_{mcs.rx_mt_name.sub('_', str(metric.lower()))}"


class Script(BaseScript, metaclass=MetricScriptBase):
    """
    Retrieve data for topology discovery
    """

    name = "Generic.Host.get_metrics"
    interface = IGetMetrics
    requires = []

    # Define counter types
    GAUGE = "gauge"
    COUNTER = "counter"

    OID_RULES = [
        OIDRule,
        BooleanRule,
        CapabilityIndexRule,
        CapabilityListRule,
        CapabilityRule,
        CounterRule,
        HiresRule,
        InterfaceRule,
        MatcherRule,
        OIDsRule,
    ]

    def __init__(self, *args, **kwargs) -> None:
        super().__init__(*args, **kwargs)
        self.metrics = []
        self.ts: int | None = None
        # SNMP batch to be collected by collect_snmp_metrics
        # oid -> BatchConfig
        self.snmp_batch: dict[str, list[BatchConfig]] = defaultdict(list)
        # Collected metric ids
        self.seen_ids = set()
        # get_labels_hash(metric type, labels) -> metric config
        self.metric_labels: dict[str, list[MetricConfig]] = {}
        self.sla_metrics: dict[tuple[str, str], int] = {}
        self.cpe_metrics: dict[tuple[str, str], int] = {}
        # metric type -> [metric config]
        self.metric_configs: dict[str, list[MetricConfig]] = defaultdict(list)

    def get_snmp_metrics_get_timeout(self) -> int:
        """
        Timeout for snmp GET request
        """
        return self.profile.snmp_metrics_get_timeout

    def get_snmp_metrics_get_chunk(self) -> int:
        """
        Aggregate up to *snmp_metrics_get_chunk* oids
        to one SNMP GET request
        """
        return self.profile.snmp_metrics_get_chunk

    @staticmethod
    def get_labels_hash(metric: str, labels: list[str]):
        if labels:
            return "\x00".join([metric, *labels])
        return metric

    def execute(
        self,
        metrics: list[dict[str, Any]] | None = None,
        collected: list[dict[str, Any]] | None = None,
        **kwargs: Any,
    ) -> list[GetMetrics]:
        """
        Metrics is a list of:
        * id -- Opaque id, must be returned back
        * metric -- Metric type
        * labels -- metric labels
        * oid -- optional oid
        * ifindex - optional ifindex
        * sla_test - optional sla test inventory
        """
        # Generate list of MetricConfig from input parameters
        sla_metrics: list[MetricCollectorConfig] = []
        cpe_metrics: list[MetricCollectorConfig] = []
        sensor_metrics: list[MetricCollectorConfig] = []
        object_metrics: list[MetricConfig] = []
        if collected:
            seq_id = 1
            for coll in collected:
                coll = MetricCollectorConfig(**coll)
                if coll.collector == "sensor":
                    sensor_metrics.append(coll)
                    continue
                if coll.collector == "sla":
                    sla_metrics.append(coll)
                    for m in coll.metrics:
                        self.sla_metrics[(coll.sla_probe, m)] = seq_id
                        seq_id += 1
                    continue
                if coll.collector == "cpe":
                    cpe_metrics.append(coll)
                    for m in coll.metrics:
                        self.cpe_metrics[(coll.cpe, m)] = seq_id
                        seq_id += 1
                    continue
                hints = coll.get_hints()
                for m in coll.metrics:
                    object_metrics.append(
                        MetricConfig(
                            id=seq_id,
                            metric=m,
                            labels=coll.labels or [],
                            ifindex=hints.get("ifindex"),
                            service=coll.service,
                        )
                    )
                    seq_id += 1
        elif metrics:
            sm = {}
            for m in metrics:
                if m["metric"] == "Sensor | Value":
                    sensor_metrics.append(
                        MetricCollectorConfig(
                            collector="sensor",
                            metrics=["Sensor | Value"],
                            labels=m.get("labels", []),
                            sensor=m.get("sensor"),
                        )
                    )
                elif m["metric"].startswith("SLA"):
                    sla_probe = m.get("sla_probe")
                    if sla_probe not in sm:
                        sm[sla_probe] = MetricCollectorConfig(
                            collector="sla",
                            metrics=[m["metric"]],
                            labels=m.get("labels", []),
                            sla_probe=sla_probe,
                        )
                    else:
                        sm[sla_probe].metrics.append(m["metric"])
                else:
                    object_metrics.append(MetricConfig(**m))
            sla_metrics = list(sm.values())
            # metrics: List[MetricConfig] = [MetricConfig(**m) for m in metrics]
        else:
            msg = "Parameter 'collected' or 'metrics' required"
            raise ValueError(msg)
        # Split by metric types
        self.metric_labels = {self.get_labels_hash(m.metric, m.labels): m for m in object_metrics}
        for m in object_metrics:
            self.metric_configs[m.metric].append(m)
        # Process metrics collection
        persistent = set()
        for m in object_metrics:
            if m.id in self.seen_ids:
                self.logger.debug("[%s] Metric type is already collected. Skipping", m.metric)
                continue  # Already collected
            if m.metric not in self._mt_map:
                self.logger.debug("[%s] Metric type is not supported. Skipping", m.metric)
                continue
            # Call handlers
            for h in self.iter_handlers(m.metric):
                hid = id(h)
                if not h.mt_volatile and hid in persistent:
                    continue  # persistent function already called
                h(self, self.metric_configs[m.metric])
                if not h.mt_volatile:
                    persistent.add(hid)
                if m.id in self.seen_ids:
                    break  # Metric collected
        # Request snmp metrics from box
        if self.snmp_batch:
            self.collect_snmp_metrics()
        # Apply sensor metrics
        if sensor_metrics:
            self.collect_sensor_metrics(sensor_metrics)
        # Apply sla metrics
        if sla_metrics:
            self.collect_sla_metrics(sla_metrics)
        if cpe_metrics:
            self.collect_cpe_metrics(cpe_metrics)
        # Apply custom metric collection processes
        self.collect_profile_metrics(object_metrics)
        return self.get_metrics()

    def clean_streaming_result(self, result):
        """
        {
            "ts": m["ts"],
            "scope": mt.scope.table_name,
            "labels": m["labels"],
            mt.field_name: m["value"],
            "_units": {mt.field_name: units},
            "managed_object": mo.bi_id,
        }
        """
        assert self.streaming is not None
        data: dict[tuple[str, tuple[Any, ...]], dict[str, Any]] = {}
        s_data = self.streaming.get_data()
        self.streaming.data = None
        managed_object = s_data["managed_object"]
        self.script_metrics["n_metrics"] = 0
        for rr in self.metrics:
            data_mt = rr["metric"].replace(" ", "_")
            if data_mt not in s_data:
                self.logger.warning("Unknown Metric Type: %s", data_mt)
                continue
            scope_name = s_data[data_mt]["scope"]
            field_name = s_data[data_mt]["field"]
            mm = (scope_name, tuple(rr["labels"]))
            if mm not in data:
                data[mm] = {
                    "ts": rr["ts"],
                    "managed_object": managed_object,
                    "scope": scope_name,
                    "labels": rr["labels"],
                    "_units": {},
                }
                if self.streaming.utc_offset:
                    data[mm]["ts"] += self.streaming.utc_offset * NS
                if rr.get("sensor"):
                    data[mm]["sensor"] = rr["sensor"]
                if rr.get("sla_probe"):
                    data[mm]["sla_probe"] = rr["sla_probe"]
                if rr.get("service"):
                    data[mm]["service"] = rr["service"]
                if rr.get("cpe"):
                    # For CPE used ID as ManagedObject
                    data[mm]["cpe"] = rr["cpe"]
                if "time_delta" in s_data[data_mt]:
                    data[mm]["time_delta"] = s_data[data_mt]["time_delta"]
                self.script_metrics["n_metrics"] += 1
            data[mm][field_name] = float(rr["value"])
            data[mm]["_units"][field_name] = rr["units"]
        return list(data.values())

    def iter_handlers(self, metric):
        """
        Generator yilding possible handlers for metrics collection in order of preference
        Args:
            metric: Metric type name
        Returns:
            callable accepting *metrics*
        """

        def is_applicable(f):
            if f.mt_has_script and f.mt_has_script not in self.scripts:
                return False
            if f.mt_has_capability and not self.has_capability(f.mt_has_capability):
                return False
            if f.mt_matcher and not getattr(self, f.mt_matcher, False):
                return False
            return not (f.mt_access == "S" and not self.has_snmp())

        pref = self.get_access_preference()
        handlers = self._mt_map[metric]
        pri = pref[0]
        sec = pref[1] if len(pref) > 1 else None
        # Iterate primary method
        for h in handlers:
            if (not h.mt_access or h.mt_access == pri) and is_applicable(h):
                yield h
        # Iterate secondary method
        if sec:
            for h in handlers:
                if h.mt_access == sec and is_applicable(h):
                    yield h

    def collect_profile_metrics(self, metrics) -> None:
        """
        Profile extension for very custom logic
        """
        # pylint: disable=unnecessary-pass

    def schedule_snmp_oids(self, rule, metric, metrics) -> None:
        """
        Schedule SNMP oid collection for given metrics.
        Used as partial function to build @metrics handler
        for JSON snmp rules
        Args:
            rule: OIDRule instance
            metrics: List of MetricConfig instances
        """
        for m in self.metric_configs[metric]:
            for oid, vtype, scale, units, labels in rule.iter_oids(self, m):
                self.snmp_batch[oid].append(
                    BatchConfig(
                        id=m.id,
                        metric=m.metric,
                        labels=labels,
                        type=vtype,
                        scale=scale,
                        units=units,
                        service=m.service,
                    )
                )
                # Mark as seen to stop further processing
                self.seen_ids.add(m.id)

    def collect_snmp_metrics(self) -> None:
        """
        Collect all scheduled SNMP metrics
        """
        # Run snmp batch
        if not self.snmp_batch:
            self.logger.debug("Nothing to fetch via SNMP")
            return
        # Build list of oids
        oids = set()
        for o in self.snmp_batch:
            if isinstance(o, str):
                oids.add(o)
            else:
                oids.update(o)
        oids = list(oids)
        results = self.snmp.get_chunked(
            oids=oids,
            chunk_size=self.get_snmp_metrics_get_chunk(),
            timeout_limits=self.get_snmp_metrics_get_timeout(),
        )
        # Process results
        for oid in self.snmp_batch:
            ts = self.get_ts()
            for batch in self.snmp_batch[oid]:
                if isinstance(oid, str):
                    if oid in results:
                        v = results[oid]
                        if v is None:
                            break
                    else:
                        self.logger.error("Failed to get SNMP OID %s", oid)
                        break
                elif callable(batch.scale):
                    # Multiple oids and calculated value
                    v = []
                    for o in oid:
                        if o in results:
                            vv = results[o]
                            if vv is None:
                                break
                            v.append(vv)
                        else:
                            self.logger.error("Failed to get SNMP OID %s", o)
                            break
                    # Check result does not contain None
                    if len(v) < len(oid):
                        self.logger.error(
                            "Cannot calculate complex value for %s due to missed values: %s",
                            oid,
                            v,
                        )
                        continue
                else:
                    self.logger.error("Cannot evaluate complex oid %s. Scale must be callable", oid)
                    continue
                bv = batch
                self.set_metric(
                    id=bv.id,
                    metric=bv.metric,
                    value=v,
                    ts=ts,
                    labels=bv.labels,
                    type=bv.type,
                    scale=bv.scale,
                    units=bv.units,
                    service=bv.service,
                )

    def get_ifindex(self, name):
        return self.ifindexes.get(name)

    def get_ts(self) -> int:
        """
        Returns current timestamp in nanoseconds
        """
        if not self.ts:
            self.ts = int(time.time() * NS)
        return self.ts

    def set_metric(
        self,
        id: int | str | tuple[str, list[str] | tuple[str, ...] | None],
        metric: str | None = None,
        value: float = 0,
        ts: int | None = None,
        labels: list[str] | tuple[str, ...] | None = None,
        type: str = "gauge",
        scale: float | Callable[..., float] = 1,
        units: str = "1",
        multi: bool = False,
        sensor: int | None = None,
        sla_probe: int | None = None,
        cpe: int | None = None,
        service: int | None = None,
    ) -> None:
        """
        Append metric to output
            Opaque id, as in request.
            May be tuple of (metric, labels), then it will be resolved automatically
            and *metric* and *labels* parameters may be ommited
        Args:
            metric: Metric type as string.
                When None, try to get metric type from id tuple
            value: Measured value
            ts: Timestamp (nanoseconds precision)
            labels: labels. Either as requested, or refined.
                When None, try to get from id tuple
                Measure type. Possible values:
                "gauge"
                "counter"
                "delta"
                "bool"
            scale: Metric scale (Multiplier to be applied after all processing).
                When callable, function will be called, passing value as positional argument
            units: Metric MeasurementUnit code. Default - Scalar
                Possible values from menu: Performance Management -> Setup -> Measurement Unit
            multi: True if single request can return several different labels.
                When False - only first call with composite labels for same labels will be returned
            sensor: Sensor Id
            sla_probe: SLA Probe Id
            cpe: CPE Id
            service: Service Id
        """
        if value == SNMP_OVERLOAD_VALUE:
            self.logger.debug("SNMP Counter is full. Skipping value...")
            noc_metrics["error", ("type", "snmp_overload_drops")] += 1
            return
        if callable(scale):
            if not isinstance(value, list):
                value = [value]
            value = scale(*value)
            scale = 1
        if sensor and sensor in self.seen_ids:
            return
        if sla_probe and (sla_probe, metric) in self.sla_metrics:
            id = self.sla_metrics[(sla_probe, metric)]
        elif sla_probe:
            return
        elif isinstance(id, tuple):
            # Composite id, extract type and labels and resolve
            if not metric:
                metric = id[0]
            if not labels:
                labels = id[1]
            mc = self.metric_labels.get(self.get_labels_hash(*id))
            if not mc:
                # Not requested, ignoring
                self.logger.info("Not requesting, ignoring")
                return
            id = mc.id
            if not multi and id in self.seen_ids:
                return  # Already seen
        self.script_metrics["n_measurements"] += 1
        self.metrics.append(
            {
                "id": id,
                "ts": ts or self.get_ts(),
                "metric": metric,
                "labels": labels or [],
                "value": value,
                "type": type,
                "units": units,
                # "scale": scale,
                "sensor": sensor,
                "sla_probe": sla_probe,
                "cpe": cpe,
                "service": service,
            }
        )
        self.seen_ids.add(id)

    def get_metrics(self):
        self.script_metrics["n_metrics"] = len(self.metrics)
        return self.metrics

    @classmethod
    def get_oid_rule(cls, name):
        """
        Returns OIDRule type by its name
        Args:
            name: oid rule type name
        Returns:
            OIDRule descendant or None
        """
        return cls._oid_rules.get(name)

    @metrics(
        ["Interface | Last Сhange"],
        volatile=False,
        access="S",
    )
    def get_interface_lastchange(self, metrics) -> None:
        uptime = self.snmp.get("1.3.6.1.2.1.1.3.0")
        oids = {mib["IF-MIB::ifLastChange", str(m.ifindex)]: m for m in metrics if m.ifindex}
        result = self.snmp.get_chunked(
            oids=list(oids),
            chunk_size=self.get_snmp_metrics_get_chunk(),
            timeout_limits=self.get_snmp_metrics_get_timeout(),
        )
        ts = self.get_ts()
        for r in result:
            mc = oids[r]
            self.set_metric(
                id=mc.id,
                metric=mc.metric,
                value=(int(int(uptime - result[r]) / 8640000)),
                ts=ts,
                labels=mc.labels,
            )

    SENSOR_OID_SCALE: dict[str, int | Callable[..., float]] = {}  # oid -> scale

    def collect_sensor_metrics(self, metrics: list[MetricCollectorConfig]) -> None:
        """
        Collect sensor metrics method. Configured by profile
        """
        for sensor in metrics:
            hints = sensor.get_hints()
            if "oid" not in hints:
                # Not collected hints
                continue
            try:
                value = self.snmp.get(str(hints["oid"]))
                self.set_metric(
                    id=sensor.sensor if sensor.sensor is not None else 0,
                    metric="Sensor | Value",
                    labels=sensor.labels,
                    value=float(value),
                    scale=self.SENSOR_OID_SCALE.get(hints["oid"], 1),
                    sensor=sensor.sensor,
                    units=hints.get("units", "1"),
                )
            except Exception:
                continue

    def collect_sla_metrics(self, metrics: list[MetricCollectorConfig]) -> None:
        """
        Collect for SLA metrics method. Replaced by profile
        """

    def collect_cpe_metrics(self, metrics: list[MetricCollectorConfig]) -> None:
        """
        Collect for CPE metrics method. Replaced by profile
        """

    # @metrics(
    #     [
    #         "Interface | DOM | RxPower",
    #         "Interface | DOM | Temperature",
    #         "Interface | DOM | TxPower",
    #         "Interface | DOM | Voltage",
    #     ],
    #     has_capability="DB | Interfaces",
    #     has_script="get_dom_status",
    #     access="C",  # CLI version
    #     volatile=False,
    # )
    # def collect_dom_metrics(self, metrics):
    #     r = {}
    #     for m in self.scripts.get_dom_status():
    #         ipath = ["", "", "", m["interface"]]
    #         if m.get("temp_c") is not None:
    #             self.set_metric(id=("Interface | DOM | Temperature", ipath), value=m["temp_c"])
    #         if m.get("voltage_v") is not None:
    #             self.set_metric(id=("Interface | DOM | Voltage", ipath), value=m["voltage_v"])
    #         if m.get("optical_rx_dbm") is not None:
    #             self.set_metric(id=("Interface | DOM | RxPower", ipath), value=m["optical_rx_dbm"])
    #         if m.get("current_ma") is not None:
    #             self.set_metric(id=("Interface | DOM | Bias Current", ipath), value=m["current_ma"])
    #         if m.get("optical_tx_dbm") is not None:
    #             self.set_metric(id=("Interface | DOM | TxPower", ipath), value=m["optical_tx_dbm"])
    #     return r
