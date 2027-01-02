# ----------------------------------------------------------------------
# SA Script base
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
import logging
import re
from collections import defaultdict
from collections.abc import Callable
from contextlib import suppress
from functools import reduce
from pathlib import Path
from time import perf_counter
from typing import TYPE_CHECKING, Any, ClassVar, cast

# Third-party modules
from atomicl import AtomicLong

if TYPE_CHECKING:
    # NOC modules
    from noc.services.activator.models.controller import ControllerConfig
    from noc.services.activator.models.streaming import StreamingConfig

# NOC modules
from noc.config import config
from noc.core.comp import smart_bytes, smart_text
from noc.core.handler import get_handler
from noc.core.interface.base import BaseInterface
from noc.core.log import PrefixLoggerAdapter
from noc.core.mac import MAC
from noc.core.matcher import match
from noc.core.profile.base import BaseProfile
from noc.core.profile.loader import loader as profile_loader
from noc.core.span import Span
from noc.core.text import ensure_match, ensure_search
from noc.core.validators import is_int

from .context import (
    CacheContextManager,
    ConfigurationContextManager,
    IgnoredExceptionsContextManager,
)
from .error import (
    CLIOperationError,
    CLISyntaxError,
    NotSupportedError,
    ScriptError,
    UnexpectedResultError,
)
from .http.base import HTTP
from .sessionstore import SessionStore
from .snmp.base import SNMP
from .snmp.beef import BeefSNMP


class BaseScript[T = dict[str, Any], P: BaseProfile = BaseProfile]:
    """Service Activation script base class"""

    # Script name in form of <vendor>.<system>.<name>
    name: str | None = None
    # Default script timeout
    TIMEOUT = config.script.timeout
    # Default session timeout
    SESSION_IDLE_TIMEOUT = config.script.session_idle_timeout
    # Default access preferene
    DEFAULT_ACCESS_PREFERENCE = "SC"
    # Enable call cache
    # If True, script result will be cached and reused
    # during lifetime of parent script
    cache = False
    # Implemented interface
    interface: ClassVar[type[BaseInterface[T]] | None] = None
    # Scripts required by generic script.
    # For common scripts - empty list
    # For generics - list of pairs (script_name, interface)
    requires = []
    base_logger = logging.getLogger(name or "script")
    # Sessions
    cli_session_store = SessionStore()
    mml_session_store = SessionStore()
    rtsp_session_store = SessionStore()
    # In session mode when active CLI session exists
    # * True -- reuse session
    # * False -- close session and run new without session context
    reuse_cli_session = True
    # In session mode:
    # Should we keep CLI session for reuse by next script
    # * True - keep CLI session for next script
    # * False - close CLI session
    keep_cli_session = True
    # For use SNMPv3 reuse EngineID from Capabilities
    # * True - Get EngineId from 'SNMP | EngineID' Capabilities
    # * False - refresh from device
    reuse_snmpv3_engine_id = True
    # Script-level matchers.
    # Override profile one
    matchers = {}

    # Error classes shortcuts
    ScriptError = ScriptError
    CLISyntaxError = CLISyntaxError
    CLIOperationError = CLIOperationError
    NotSupportedError = NotSupportedError
    UnexpectedResultError = UnexpectedResultError

    hexbin = {
        "0": "0000",
        "1": "0001",
        "2": "0010",
        "3": "0011",
        "4": "0100",
        "5": "0101",
        "6": "0110",
        "7": "0111",
        "8": "1000",
        "9": "1001",
        "a": "1010",
        "b": "1011",
        "c": "1100",
        "d": "1101",
        "e": "1110",
        "f": "1111",
    }

    cli_protocols = {
        "telnet": "noc.core.script.cli.telnet.TelnetCLI",
        "ssh": "noc.core.script.cli.ssh.SSHCLI",
        "beef": "noc.core.script.cli.beef.BeefCLI",
    }

    mml_protocols = {"telnet": "noc.core.script.mml.telnet.TelnetMML"}

    rtsp_protocols = {"tcp": "noc.core.script.rtsp.base.RTSPBase"}
    # Override access preferences for script
    # S - always try SNMP first
    # C - always try CLI first
    # None - use default preferences
    always_prefer = None

    def __init__(
        self,
        service,
        credentials,
        args=None,
        capabilities=None,
        version=None,
        parent=None,
        timeout=None,
        name=None,
        session=None,
        session_idle_timeout=None,
        streaming=None,
        controller=None,
        labels: set[str] | None = None,
    ) -> None:
        self.service = service
        self.tos = config.activator.tos
        self.pool = config.pool
        self.parent = parent
        self._motd = None
        name = name or self.name
        assert name is not None
        self.logger = PrefixLoggerAdapter(
            self.base_logger,
            f"{self.name}] [{(credentials or {}).get('address', '-') if isinstance(credentials, dict) else '-'}",
        )
        if self.parent:
            profile = self.parent.profile
        else:
            profile = profile_loader.get_profile(".".join(name.split(".")[:2]))()
        self.profile: P = cast("P", profile)
        self.credentials = credentials or {}
        if self.is_beefed:
            self.credentials["snmp_ro"] = "public"  # For core.snmp.base check
        self.version = version or {}
        self.capabilities = capabilities or {}
        self.timeout = timeout or self.get_timeout()
        self.start_time: float | None = None
        self._interface = self.interface()
        self.args = self.clean_input(args) if args else {}
        self.cli_stream = None
        self.mml_stream = None
        self.rtsp_stream = None
        self._snmp: SNMP | None = None
        self._http: HTTP | None = None
        self.to_disable_pager = not self.parent and self.profile.command_disable_pager
        self.scripts = ScriptsHub(self)
        # Store session id
        self.session = session
        self.session_idle_timeout = session_idle_timeout or self.SESSION_IDLE_TIMEOUT
        self.streaming: StreamingConfig | None = streaming
        if self.parent:
            self.controller: ControllerConfig | None = self.parent.controller
        else:
            self.controller = controller
        self.labels = labels or set()
        # Cache CLI and SNMP calls, if set
        self.is_cached = False
        # Suitable only when self.parent is None.
        # Cached results for scripts marked with "cache"
        self.call_cache = {}
        # Suitable only when self.parent is None
        # Cached results of self.cli calls
        self.cli_cache = {}
        self.http_cache = {}
        self.partial_result = None
        # @todo: Get native encoding from ManagedObject
        self.native_encoding = "utf8"
        # Tracking
        self.to_track = False
        self.cli_tracked_data = {}  # command -> [packets]
        self.cli_tracked_command = None
        # state -> [..]
        self.cli_fsm_tracked_data = {}
        if not parent and version and not name.endswith(".get_version"):
            self.logger.debug("Filling get_version cache with %s", version)
            s = name.split(".")
            self.set_cache(f"{s[0]}.{s[1]}.get_version", {}, version)
        if (
            self.is_beefed
            and not parent
            and not name.endswith(".get_capabilities")
            and not name.endswith(".get_version")
        ):
            self.capabilities = self.scripts.get_capabilities()
            self.logger.info("Filling capabilities with %s", self.capabilities)
        # Fill matchers
        if not name.endswith(".get_version"):
            self.apply_matchers()
        if self.profile.setup_script:
            self.profile.setup_script(self)
        # Script perf metrics
        self.script_metrics = defaultdict(lambda: AtomicLong(0))

    def __call__(self, *args: Any, **kwargs: Any) -> T:
        self.args = kwargs
        return self.run()

    @property
    def snmp(self) -> SNMP:
        if not self._snmp:
            if self.parent:
                self._snmp = self.root.snmp
            elif self.is_beefed:
                self._snmp = BeefSNMP(self)
            else:
                snmp_rate_limit = self.credentials.get("snmp_rate_limit", None) or None
                if snmp_rate_limit is None:
                    snmp_rate_limit = self.profile.get_snmp_rate_limit(self)
                self._snmp = SNMP(self, rate=snmp_rate_limit)
        return self._snmp

    @property
    def http(self) -> HTTP:
        if not self._http:
            if self.parent:
                self._http = self.root.http
            else:
                self._http = HTTP(self)
        return self._http

    def apply_matchers(self) -> None:
        """Process matchers and apply is_XXX properties"""

        def get_matchers(c, matchers):
            return {m: match(c, matchers[m]) for m in matchers}

        # Match context
        ctx = self.version or {}
        if self.capabilities:
            ctx["caps"] = self.capabilities
        # Calculate matches
        v = get_matchers(ctx, self.profile.matchers)
        v.update(get_matchers(ctx, self.matchers))
        for k in v:
            self.logger.debug("%s = %s", k, v[k])
            setattr(self, k, v[k])

    def clean_input(self, args):
        """Cleanup input parameters against interface"""
        return self._interface.script_clean_input(self.profile, **args)

    def clean_output(self, result: T) -> T:
        """Clean script result against interface"""
        return self._interface.script_clean_result(self.profile, result)

    def clean_streaming_result(self, result: T) -> T:
        """
        Args:
            result
        """
        if self.streaming and self.streaming.data and isinstance(result, dict):
            result.update(self.streaming.get_data())
        elif self.streaming and self.streaming.data and isinstance(result, list):
            data = self.streaming.get_data()
            for ss in result:
                ss.update(data)
        return result

    def run(self) -> T:
        """Run script"""
        with Span(server="activator", service=self.name, in_label=self.credentials.get("address")):
            self.start_time = perf_counter()
            self.logger.debug("Running. Input arguments: %s, timeout %s", self.args, self.timeout)
            # Use cached result when available
            cache_hit = False
            if self.cache and self.parent:
                with suppress(KeyError):
                    result = self.get_cache(self.name, self.args)
                    self.logger.info("Using cached result")
                    cache_hit = True
            # Execute script
            if not cache_hit:
                try:
                    result = self.execute(**self.args)
                    if self.cache and self.parent and result:
                        self.logger.info("Caching result")
                        self.set_cache(self.name, self.args, result)
                finally:
                    if not self.parent:
                        # Close SNMP socket when necessary
                        self.close_snmp()
                        # Close CLI socket when necessary
                        self.close_cli_stream()
                        # Close MML socket when necessary
                        self.close_mml_stream()
                        # Close RTSP socket when necessary
                        self.close_rtsp_stream()
                        # Close HTTP Client
                        self.http.close()

            # Clean result
            result = self.clean_output(result)
            self.logger.debug("Result: %s", result)
            runtime = perf_counter() - self.start_time
            self.logger.info("Complete (%.2fms)", runtime * 1000)
            self.script_metrics["duration_ms"] = runtime * 1000
            if self.streaming:
                result = self.clean_streaming_result(result)
        return result

    @classmethod
    def compile_match_filter(cls, *args, **kwargs) -> Callable[[Any, Any], Any]:
        # pylint: disable=undefined-variable
        """Compile arguments into version check function
        Returns callable accepting self and version hash arguments
        """
        c: list[Callable[[Any, Any], Any]] = [lambda self, x, g=f: g(x) for f in args]
        for k, v in kwargs.items():
            # Split to field name and lookup operator
            if "__" in k:
                f, o = k.split("__")
            else:
                f = k
                o = "exact"
                # Check field name
            if f not in ("vendor", "platform", "version", "image"):
                msg = f"Invalid field '{f}'"
                raise Exception(msg)
                # Compile lookup functions
            if o == "exact":
                c.append(lambda self, x, f=f, v=v: x[f] == v)
            elif o == "iexact":
                c.append(lambda self, x, f=f, v=v: x[f].lower() == v.lower())
            elif o == "startswith":
                c.append(lambda self, x, f=f, v=v: x[f].startswith(v))
            elif o == "istartswith":
                c.append(lambda self, x, f=f, v=v: x[f].lower().startswith(v.lower()))
            elif o == "endswith":
                c.append(lambda self, x, f=f, v=v: x[f].endswith(v))
            elif o == "iendswith":
                c.append(lambda self, x, f=f, v=v: x[f].lower().endswith(v.lower()))
            elif o == "contains":
                c.append(lambda self, x, f=f, v=v: v in x[f])
            elif o == "icontains":
                c.append(lambda self, x, f=f, v=v: v.lower() in x[f].lower())
            elif o == "in":
                c.append(lambda self, x, f=f, v=v: x[f] in v)
            elif o == "regex":
                c.append(lambda self, x, f=f, v=re.compile(v): v.search(x[f]) is not None)
            elif o == "iregex":
                c.append(
                    lambda self, x, f=f, v=re.compile(v, re.IGNORECASE): v.search(x[f]) is not None
                )
            elif o == "isempty":  # Empty string or null
                c.append(lambda self, x, f=f, v=v: not x[f] if v else x[f])
            elif f == "version":
                if o == "lt":  # <
                    c.append(lambda self, x, v=v: self.profile.cmp_version(x["version"], v) < 0)
                elif o == "lte":  # <=
                    c.append(lambda self, x, v=v: self.profile.cmp_version(x["version"], v) <= 0)
                elif o == "gt":  # >
                    c.append(lambda self, x, v=v: self.profile.cmp_version(x["version"], v) > 0)
                elif o == "gte":  # >=
                    c.append(lambda self, x, v=v: self.profile.cmp_version(x["version"], v) >= 0)
                else:
                    msg = f"Invalid lookup operation: {o}"
                    raise Exception(msg)
            else:
                msg = f"Invalid lookup operation: {o}"
                raise Exception(msg)
        # Combine expressions into single lambda
        r = reduce(
            lambda x, y: lambda self, v, x=x, y=y: x(self, v) and y(self, v),  # pylint: disable=undefined-variable
            c,
            lambda self, x: True,
        )
        return cast("Callable[[Any, Any], Any]", r)

    def match_version(self, *args, **kwargs):
        """Compile and evaluate a version/platform filter inline"""
        if not self.version:
            self.version = self.scripts.get_version()
        return self.compile_match_filter(*args, **kwargs)(self, self.version)

    def execute(self, *args: Any, **kwargs: Any) -> Any:
        """Default script behavior:
        Dispatch between CLI and SNMP access methods
        """
        # New SNMP/CLI API
        return self.call_method(
            cli_handler=self.execute_cli, snmp_handler=self.execute_snmp, **kwargs
        )

    def call_method(self, cli_handler=None, snmp_handler=None, fallback_handler=None, **kwargs):
        """Call function depending on access_preference

        Args:
            cli_handler: String or callable to call on CLI access method
            snmp_handler: String or callable to call on SNMP access
                method
            fallback_handler: String or callable to call if no access
                method matched
            **kwargs
        """
        assert self.name is not None
        # Select proper handler
        access_preference = self.get_access_preference() + "*"
        for m in access_preference:
            # Select proper handler
            if m == "C":
                handler = cli_handler
            elif m == "S":
                if self.has_snmp() or self.name.endswith(".get_version"):
                    handler = snmp_handler
                else:
                    self.logger.debug("SNMP is not enabled. Passing to next method")
                    continue
            elif m == "*":
                handler = fallback_handler
            else:
                msg = f"Invalid access method '{m}'"
                raise self.NotSupportedError(msg)
            # Resolve handler when necessary
            if isinstance(handler, str):
                handler = getattr(self, handler, None)
            if handler is None:
                self.logger.debug("No '%s' handler. Passing to next method", m)
                continue
            # Call handler
            try:
                r = handler(**kwargs)
                if isinstance(r, PartialResult):
                    if self.partial_result:
                        self.partial_result.update(r.result)
                    else:
                        self.partial_result = r.result
                    self.logger.debug(
                        "Partial result: %r. Passing to next method", self.partial_result
                    )
                else:
                    return r
            except self.snmp.TimeOutError as e:
                self.logger.info("SNMP timeout. Passing to next method")
                if access_preference == "S*":
                    self.logger.info("Last S method break by timeout.")
                    raise self.snmp.TimeOutError from e
            except NotImplementedError:
                self.logger.debug(
                    "Access method '%s' is not implemented. Passing to next method", m
                )
        msg = f"Access preference '{access_preference[:-1]}' is not supported"
        raise self.NotSupportedError(msg)

    def execute_cli(self, **kwargs) -> Any:
        """Process script using CLI

        Args:
            **kwargs
        """
        msg = "execute_cli() is not implemented"
        raise NotImplementedError(msg)

    def execute_snmp(self, **kwargs) -> Any:
        """Process script using SNMP

        Args:
            **kwargs
        """
        msg = "execute_snmp() is not implemented"
        raise NotImplementedError(msg)

    def cleaned_config(self, config):
        """Clean up config from all unnecessary trash"""
        return self.profile.cleaned_config(config)

    def strip_first_lines(self, text, lines: int = 1):
        """Strip first *lines*"""
        t = text.split("\n")
        if len(t) <= lines:
            return ""
        return "\n".join(t[lines:])

    def expand_rangelist(self, s):
        """Expand expressions like "1,2,5-7" to [1, 2, 5, 6, 7]"""
        result = {}
        for x in s.split(","):
            x = x.strip()
            if x == "":
                continue
            if "-" in x:
                left, right = [int(y) for y in x.split("-")]
                if left > right:
                    x = right
                    right = left
                    left = x
                for i in range(left, right + 1):
                    result[i] = None
            else:
                result[int(x)] = None
        return sorted(result.keys())

    rx_detect_sep = re.compile(r"^(.*?)\d+$")

    def expand_interface_range(self, s):
        """Convert interface range expression to a list
        of interfaces
        "Gi 1/1-3,Gi 1/7" -> ["Gi 1/1", "Gi 1/2", "Gi 1/3", "Gi 1/7"]
        "1:1-3" -> ["1:1", "1:2", "1:3"]
        "1:1-1:3" -> ["1:1", "1:2", "1:3"]

        Args:
            s: Comma-separated list
        """
        r = set()
        for x in s.split(","):
            x = x.strip()
            if not x:
                continue
            if "-" in x:
                # Expand range
                f, t = [y.strip() for y in x.split("-")]
                # Detect common prefix
                match = self.rx_detect_sep.match(f)
                if not match:
                    raise ValueError(x)
                prefix = match.group(1)
                # Detect range boundaries
                start = int(f[len(prefix) :])
                if is_int(t):
                    stop = int(t)  # Just integer
                else:
                    if not t.startswith(prefix):
                        raise ValueError(x)
                    stop = int(t[len(prefix) :])  # Prefixed
                if start > stop:
                    raise ValueError(x)
                for i in range(start, stop + 1):
                    r.add(prefix + str(i))
            else:
                r.add(x)
        return sorted(r)

    def macs_to_ranges(self, macs):
        """Converts list of macs to rangea

        Args:
            macs: Iterable yielding mac addresses

        Returns:
            [(from, to), ..]
        """
        r = []
        for m in sorted(MAC(x) for x in macs):
            if r:
                if r[-1][1].shift(1) == m:
                    # Expand last range
                    r[-1][1] = m
                else:
                    r.append([m, m])
            else:
                r.append([m, m])
        return [(str(x[0]), str(x[1])) for x in r]

    def hexstring_to_mac(self, s):
        """Convert a 6-octet string to MAC address"""
        return ":".join(f"{ord(x):02X}" for x in s)

    @property
    def root(self):
        """Get root script"""
        if self.parent:
            return self.parent.root
        return self

    def get_cache(self, key1, key2):
        """Get cached result or raise KeyError"""
        s = self.root
        return s.call_cache[repr(key1)][repr(key2)]

    def set_cache(self, key1, key2, value) -> None:
        """Set cached result"""
        key1 = repr(key1)
        key2 = repr(key2)
        s = self.root
        if key1 not in s.call_cache:
            s.call_cache[key1] = {}
        s.call_cache[key1][key2] = value

    def configure(self) -> ConfigurationContextManager:
        """Returns configuration context"""
        return ConfigurationContextManager(self)

    def cached(self) -> CacheContextManager:
        """Return cached context managed. All nested CLI and SNMP GET/GETNEXT
        calls will be cached.

        Usage:

        with self.cached():
            self.cli(".....)
            self.scripts.script()
        """
        return CacheContextManager(self)

    def enter_config(self) -> None:
        """Enter configuration mote"""
        if self.profile.command_enter_config:
            self.cli(self.profile.command_enter_config)

    def leave_config(self) -> None:
        """Leave configuration mode"""
        if self.profile.command_leave_config:
            self.cli(self.profile.command_leave_config)
            self.cli("")  # Guardian empty command to wait until configuration is finally written

    def save_config(self, immediately: bool = False) -> None:
        """Save current config"""
        if immediately:
            if self.profile.command_save_config:
                self.cli(self.profile.command_save_config)
        else:
            self.schedule_to_save()

    def schedule_to_save(self) -> None:
        self.need_to_save = True
        if self.parent:
            self.parent.schedule_to_save()

    def set_motd(self, motd) -> None:
        self._motd = motd

    @property
    def motd(self):
        """Return message of the day"""
        if self._motd:
            return self._motd
        return self.get_cli_stream().get_motd()

    @classmethod
    def ensure_search(cls, rx: str | re.Pattern[str], s: str, flags: int = 0) -> re.Match[str]:
        """
        Search for a regular expression in a string, ensuring a match.

        Wraps :func:`~noc.core.text.ensure_search`, raising
        :class:`~noc.core.script.error.UnexpectedResultError` if the
        pattern does not match, so that callers may safely dereference
        the match object.

        Args:
            rx: Pattern to search for. A string or a compiled regular expression.
            s: String to search in.
            flags: Optional flags to control how the search is performed.
                Only applied when ``rx`` is a string.

        Returns:
            The first match object found in ``s``.

        Raises:
            noc.core.script.error.UnexpectedResultError: If the pattern
                does not match ``s``.
        """
        return ensure_search(rx, s, flags)

    @classmethod
    def ensure_match(cls, rx: str | re.Pattern[str], s: str, flags: int = 0) -> re.Match[str]:
        """
        Match a regular expression at the beginning of a string, ensuring a match.

        Wraps :func:`~noc.core.text.ensure_match`, raising
        :class:`~noc.core.script.error.UnexpectedResultError` if the
        pattern does not match, so that callers may safely dereference
        the match object.

        Args:
            rx: Pattern to match. A string or a compiled regular expression.
            s: String to match against.
            flags: Optional flags to control how the match is performed.
                Only applied when ``rx`` is a string.

        Returns:
            The match object at the beginning of ``s``.

        Raises:
            noc.core.script.error.UnexpectedResultError: If the pattern
                does not match the beginning of ``s``.
        """
        return ensure_match(rx, s, flags)

    _match_lines_cache = {}

    @classmethod
    def match_lines(cls, rx, s):
        k = id(rx)
        if k not in cls._match_lines_cache:
            _rx = [re.compile(line, re.IGNORECASE) for line in rx]
            cls._match_lines_cache[k] = _rx
        else:
            _rx = cls._match_lines_cache[k]
        ctx = {}
        idx = 0
        r = _rx[0]
        for line in s.splitlines():
            line = line.strip()
            match = r.search(line)
            if match:
                ctx.update(match.groupdict())
                idx += 1
                if idx == len(_rx):
                    return ctx
                r = _rx[idx]
        return None

    def find_re(self, iter, s):
        """Find first matching regular expression
        or raise Unexpected result error
        """
        for r in iter:
            if r.search(s):
                return r
        raise UnexpectedResultError

    def hex_to_bin(self, s):
        """Convert hexadecimal string to boolean string.
        All non-hexadecimal characters are ignored

        Args:
            s: Input string

        Returns:
            str: Boolean string
        """
        return "".join(self.hexbin[c] for c in "".join(f"{ord(d):02x}" for d in s))

    def push_prompt_pattern(self, pattern) -> None:
        self.get_cli_stream().push_prompt_pattern(pattern)

    def pop_prompt_pattern(self) -> None:
        self.get_cli_stream().pop_prompt_pattern()

    def has_oid(self, oid):
        """Check object responses to oid"""
        try:
            return bool(self.snmp.get(oid))
        except self.snmp.TimeOutError:
            return False

    def get_timeout(self):
        return self.TIMEOUT

    def cli(
        self,
        cmd: str,
        command_submit: bytes | None = None,
        bulk_lines: Any = None,
        list_re: Any = None,
        cached: bool = False,
        file: str | None = None,
        ignore_errors: Any = False,
        allow_empty_response: Any = True,
        nowait: Any = False,
        obj_parser: Any = None,
        cmd_next: Any = None,
        cmd_stop: Any = None,
        labels: str | set[str] | None = None,
    ) -> Any:
        """Execute CLI command and return result. Initiate cli session
        when necessary.

        if list_re is None, return a string
        if list_re is regular expression object, return a list of dicts (group name -> value),
            one dict per matched line

        Args:
            cmd: CLI command to execute
            command_submit: Optional suffix to submit command. Profile's
                one used by default
            bulk_lines
            list_re
            cached: True if result of execution may be cached
            file: Path to the file containing debugging result
            ignore_errors
            allow_empty_response: Allow empty output. If False - ignore
                prompt and wait output
            nowait
            labels
        """

        def format_result(result):
            if list_re:
                x = []
                for line in result.splitlines():
                    match = list_re.match(line.strip())
                    if match:
                        x.append(match.groupdict())
                return x
            return result

        if file:
            # Read from file
            with Path(file).open() as f:
                return format_result(f.read())
        if cached:
            # Cached result
            r = self.root.cli_cache.get(cmd)
            if r is not None:
                self.logger.debug("Use cached result")
                return format_result(r)
        # Effective command submit suffix
        if command_submit is None:
            command_submit = self.profile.command_submit
        # Encode submitted command
        submitted_cmd = smart_bytes(cmd, encoding=self.native_encoding) + command_submit
        # Run command
        stream = self.get_cli_stream()
        if self.to_track:
            self.cli_tracked_command = cmd
        r = stream.execute(
            submitted_cmd,
            obj_parser=obj_parser,
            cmd_next=cmd_next,
            cmd_stop=cmd_stop,
            ignore_errors=ignore_errors,
            allow_empty_response=allow_empty_response,
            labels=labels,
        )
        if isinstance(r, bytes):
            r = smart_text(r, errors="ignore", encoding=self.native_encoding)
        if isinstance(r, str):
            # Check for syntax errors
            if not ignore_errors:
                # Then check for operation error
                if (
                    self.profile.rx_pattern_operation_error
                    and self.profile.rx_pattern_operation_error_str.search(r)
                ):
                    raise self.CLIOperationError(r)
            # Echo cancelation
            r = self.echo_cancelation(r, cmd)
            # Store cli cache when necessary
            if cached:
                self.root.cli_cache[cmd] = r
        return format_result(r)

    def echo_cancelation(self, r: str, cmd: str) -> str:
        """Adaptive echo cancelation

        Args:
            r
            cmd
        """
        if r[:4096].lstrip().startswith(cmd):
            r = r.lstrip()
            if r.startswith(cmd + "\n"):
                # Remove first line
                r = self.strip_first_lines(r.lstrip())
            else:
                # Some switches, like ProCurve do not send \n after the echo
                r = r[len(cmd) :]
        return r

    def get_cli_stream(self):
        if self.parent:
            return self.root.get_cli_stream()
        if not self.cli_stream and self.session:
            # Try to get cached session's CLI
            self.cli_stream = self.cli_session_store.get(self.session)
            if self.cli_stream:
                if self.to_reuse_cli_session():
                    self.logger.debug("Using cached session's CLI")
                    self.cli_stream.set_script(self)
                else:
                    self.logger.debug("Script cannot reuse existing CLI session, starting new one")
                    self.close_cli_stream()
        if not self.cli_stream:
            protocol = self.credentials.get("cli_protocol", "telnet")
            self.logger.debug("Open %s CLI", protocol)
            self.cli_stream = get_handler(self.cli_protocols[protocol])(self, tos=self.tos)
            # Store to the sessions
            if self.session:
                self.cli_session_store.put(self.session, self.cli_stream)
            self.cli_stream.setup_session()
            # Disable pager when necessary
            # @todo: Move to CLI
            if self.to_disable_pager:
                self.logger.debug("Disable paging")
                self.to_disable_pager = False
                match self.profile.command_disable_pager:
                    case str():
                        self.cli(self.profile.command_disable_pager, ignore_errors=True)
                    case list():
                        for cmd in self.profile.command_disable_pager:
                            self.cli(cmd, ignore_errors=True)
                    case _:
                        raise UnexpectedResultError
        return self.cli_stream

    def close_cli_stream(self) -> None:
        if self.parent:
            return
        if self.cli_stream:
            if self.session and self.to_keep_cli_session():
                # Return cli stream to pool
                self.cli_session_store.put(self.session, self.cli_stream, self.session_idle_timeout)
            else:
                self.cli_stream.shutdown_session()
                self.cli_stream.close()
            self.cli_stream = None

    def close_snmp(self) -> None:
        if self.parent:
            return
        if self._snmp:
            self._snmp.close()
            self._snmp = None

    def mml(self, cmd, **kwargs):
        """Execute MML command and return result. Initiate MML session when necessary

        Args:
            cmd
            **kwargs
        """
        stream = self.get_mml_stream()
        return stream.execute(cmd, **kwargs)

    def get_mml_stream(self):
        if self.parent:
            return self.root.get_mml_stream()
        if not self.mml_stream and self.session:
            # Try to get cached session's CLI
            self.mml_stream = self.mml_session_store.get(self.session)
            if self.mml_stream:
                if self.to_reuse_cli_session():
                    self.logger.debug("Using cached session's MML")
                    self.mml_stream.set_script(self)
                else:
                    self.logger.debug("Script cannot reuse existing MML session, starting new one")
                    self.close_mml_stream()
        if not self.mml_stream:
            protocol = self.credentials.get("cli_protocol", "telnet")
            self.logger.debug("Open %s MML", protocol)
            self.mml_stream = get_handler(self.mml_protocols[protocol])(self, tos=self.tos)
            # Store to the sessions
            if self.session:
                self.mml_session_store.put(self.session, self.mml_stream)
        return self.mml_stream

    def close_mml_stream(self) -> None:
        if self.parent:
            return
        if self.mml_stream:
            if self.session and self.to_keep_cli_session():
                self.mml_session_store.put(self.session, self.mml_stream, self.session_idle_timeout)
            else:
                self.mml_stream.close()
            self.cli_stream = None

    def rtsp(self, method, path, **kwargs):
        """Execute RTSP command and return result. Initiate RTSP session when necessary

        Args:
            method
            path
            **kwargs
        """
        stream = self.get_rtsp_stream()
        return stream.execute(path, method, **kwargs)

    def get_rtsp_stream(self):
        if self.parent:
            return self.root.get_rtsp_stream()
        if not self.rtsp_stream and self.session:
            # Try to get cached session's CLI
            self.rtsp_stream = self.rtsp_session_store.get(self.session)
            if self.rtsp_stream:
                if self.to_reuse_cli_session():
                    self.logger.debug("Using cached session's RTSP")
                    self.rtsp_stream.set_script(self)
                else:
                    self.logger.debug("Script cannot reuse existing RTSP session, starting new one")
                    self.close_rtsp_stream()
        if not self.rtsp_stream:
            protocol = "tcp"
            self.logger.debug("Open %s RTSP", protocol)
            self.rtsp_stream = get_handler(self.rtsp_protocols[protocol])(self, tos=self.tos)
            # Store to the sessions
            if self.session:
                self.rtsp_session_store.put(self.session, self.rtsp_stream)
        return self.rtsp_stream

    def close_rtsp_stream(self) -> None:
        if self.parent:
            return
        if self.rtsp_stream:
            if self.session and self.to_keep_cli_session():
                self.rtsp_session_store.put(
                    self.session, self.rtsp_stream, self.session_idle_timeout
                )
            else:
                self.rtsp_stream.close()
            self.cli_stream = None

    def close_current_session(self) -> None:
        if self.session:
            self.close_session(self.session)

    @classmethod
    def close_session(cls, session_id) -> None:
        """Explicit session closing"""
        cls.cli_session_store.remove(session_id, shutdown=True)
        cls.mml_session_store.remove(session_id, shutdown=True)
        cls.rtsp_session_store.remove(session_id, shutdown=True)

    def get_access_preference(self):
        preferred = self.get_always_preferred()
        r = self.credentials.get("access_preference", self.DEFAULT_ACCESS_PREFERENCE)
        if preferred and preferred in r:
            return preferred + "".join(x for x in r if x != preferred)
        return r

    def get_always_preferred(self):
        """Return always preferred access method"""
        return self.always_prefer

    def has_cli_access(self):
        return "C" in self.get_access_preference()

    def has_snmp_access(self):
        return "S" in self.get_access_preference() and self.has_snmp()

    def has_cli_only_access(self):
        return self.has_cli_access() and not self.has_snmp_access()

    def has_snmp_only_access(self):
        return not self.has_cli_access() and self.has_snmp_access()

    def has_snmp(self) -> bool:
        """Check whether equipment has SNMP enabled"""
        # Check Credential
        snmp_version = self.credentials.get("snmp_version") or "v2c"
        if snmp_version != "v3" and not self.credentials.get("snmp_ro"):
            # V1,V2 credential check
            return False
        if snmp_version == "v3" and not self.credentials.get("snmp_username"):
            # V3 credential check
            return False
        # Check Caps
        if "SNMP" not in self.capabilities:
            return True
        # If having SNMP caps
        return self.has_capability("SNMP")

    def has_snmp_v1(self):
        return self.has_capability("SNMP | v1")

    def has_snmp_v2c(self):
        return self.has_capability("SNMP | v2c")

    def has_snmp_v3(self):
        return self.has_capability("SNMP | v3")

    def has_snmp_bulk(self):
        """Check whether equipment supports SNMP BULK"""
        return self.has_capability("SNMP | Bulk")

    def get_snmp_bulk_repetition(self):
        if not self.has_capability("SNMP | Bulk | Max Repetition"):
            return None
        return self.capabilities.get("SNMP | Bulk | Max Repetition")

    def has_capability(self, capability, allow_zero: bool = False):
        """Check whether equipment supports capability"""
        if allow_zero:
            return self.capabilities.get(capability) is not None
        return bool(self.capabilities.get(capability))

    def ignored_exceptions(self, iterable) -> IgnoredExceptionsContextManager:
        """Context manager to silently ignore specified exceptions"""
        return IgnoredExceptionsContextManager(iterable)

    def iter_pairs(self, g, offset: int = 0):
        """Convert iterable g to a pairs
        i.e.
        [1, 2, 3, 4] -> [(1, 2), (3, 4)]

        Args:
            g: Iterable
            offset: Skip first recirds
        """
        g = iter(g)
        if offset:
            for _ in range(offset):
                next(g)
        return zip(g, g)

    def to_reuse_cli_session(self):
        return self.reuse_cli_session

    def to_keep_cli_session(self):
        return self.keep_cli_session

    def start_tracking(self) -> None:
        self.logger.debug("Start tracking")
        self.to_track = True

    def stop_tracking(self) -> None:
        self.logger.debug("Stop tracking")
        self.to_track = False
        self.cli_tracked_data = {}

    def push_cli_tracking(self, r, state) -> None:
        if state == "prompt":
            if self.cli_tracked_command in self.cli_tracked_data:
                self.cli_tracked_data[self.cli_tracked_command].append(r)
            else:
                self.cli_tracked_data[self.cli_tracked_command] = [r]
        elif state in self.cli_fsm_tracked_data:
            self.cli_fsm_tracked_data[state].append(r)
        else:
            self.cli_fsm_tracked_data[state] = [r]

    def push_snmp_tracking(self, oid, tlv) -> None:
        self.logger.debug("PUSH SNMP %s: %r", oid, tlv)

    def iter_cli_tracking(self):
        """Yields command, packets for collected data"""
        for cmd in self.cli_tracked_data:
            self.logger.debug("Collecting %d tracked CLI items", len(self.cli_tracked_data[cmd]))
            yield cmd, self.cli_tracked_data[cmd]
        self.cli_tracked_data = {}

    def iter_cli_fsm_tracking(self):
        for state in self.cli_fsm_tracked_data:
            yield state, self.cli_fsm_tracked_data[state]

    def request_beef(self):
        """Download and return beef"""
        if not hasattr(self, "_beef"):
            self.logger.debug("Requesting beef")
            beef_storage_url = self.credentials.get("beef_storage_url")
            beef_path = self.credentials.get("beef_path")
            if not beef_storage_url:
                self.logger.debug("No storage URL")
                self._beef = None
                return None
            if not beef_path:
                self.logger.debug("No beef path")
                self._beef = None
                return None
            from .beef import Beef

            try:
                beef = Beef.load(beef_storage_url, beef_path)
            except OSError as e:
                self.logger.error("Beef load error: %s", e)
                return None
            self._beef = beef
        return self._beef

    @property
    def is_beefed(self):
        return self.credentials.get("cli_protocol") == "beef"

    def get_labels(self) -> set[str]:
        return self.labels

    def add_label(self, label: str) -> None:
        self.labels.add(label)

    def delete_label(self, label: str) -> None:
        try:
            self.labels.remove(label)
        except KeyError:
            self.logger.warning("Can't remove a label '%s' from labels", label)

    def apply_metrics(self, d):
        """Apply metrics value to dictionary d

        Args:
            d: Dictionary
        """
        for k, v in self.script_metrics.items():
            if isinstance(v, AtomicLong):
                v = v.value
            d[k] = v
        return d


class ScriptsHub:
    """Object representing Script.scripts structure.
    Returns initialized child script which can be used ans callable
    """

    class _CallWrapper:
        def __init__(self, script_class, parent) -> None:
            self.parent = parent
            self.script_class = script_class

        def __call__(self, **kwargs):
            return self.script_class(
                parent=self.parent,
                service=self.parent.service,
                args=kwargs,
                credentials=self.parent.credentials,
                capabilities=self.parent.capabilities,
                version=self.parent.version,
                timeout=self.parent.timeout,
            ).run()

    def __init__(self, script) -> None:
        self._script = script

    def __getattr__(self, item):
        if item.startswith("_"):
            return self.__dict__[item]
        from .loader import loader as script_loader

        sc = script_loader.get_script(f"{self._script.profile.name}.{item}")
        if sc:
            return self._CallWrapper(sc, self._script)
        raise AttributeError(item)

    def __contains__(self, item):
        """Check object has script name"""
        from .loader import loader as script_loader

        if "." not in item:
            # Normalize to full name
            item = f"{self._script.profile.name}.{item}"
        return script_loader.has_script(item)


class PartialResult:
    __slots__ = ["result"]

    def __int__(self, **kwargs) -> None:
        self.result = kwargs
