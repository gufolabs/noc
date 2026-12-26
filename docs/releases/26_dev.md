# NOC 26-dev [Unreleased]

This changelog covers the upcoming NOC 26 release, which has not yet been released. It will be updated continuously as development progresses.

## Highlights

### NOC Pro Foundation

NOC 26 lays the foundation for NOC Pro, an enhanced edition available to all subscription customers. Compared to the standard NOC edition, NOC Pro is designed to provide stronger security, support for more robust cryptographic protocols, and improved scalability. This establishes the foundation for meeting more demanding security and deployment requirements in enterprise and large-scale environments.

### JavaScript Build Pipeline

NOC 26 introduces a new build pipeline for the JavaScript frontend. Previously, the UI loaded a large number of individual JavaScript files following the traditional Ext JS convention. The new pipeline bundles the code into optimized JavaScript assets, removes unused code, and enables efficient browser caching. As a result, the NOC application loads in under one second, while smaller bundles improve the experience on slow network connections, particularly for field engineers. Build-time JavaScript checks also help catch errors earlier.

### Modern HTTP Serving and Security

NOC 26 replaces Uvicorn with Granian as the ASGI server for Starlette, simplifying the deployment architecture and reducing the number of infrastructure components. Granian's built-in static file serving eliminates the need for a separate static file server, while its HTTP/2 support lays the groundwork for modernizing inter-service communication. This architectural evolution also paves the way for introducing mutual TLS (mTLS) between NOC services, strengthening security through authenticated and encrypted internal connections.

### Python 3.14 and Runtime Modernization

NOC 26 moves to Python 3.14, accompanied by extensive code modernization, updated dependencies, improved typing, and a transition from Motor to the asynchronous PyMongo client. These changes establish a more modern and maintainable foundation for future development.

### ARM64 (AArch64) Support

Starting with NOC 26, the platform supports the ARM64 (AArch64) architecture across physical hosts, virtual machines, and containers. This enables deployment on modern ARM-based servers and cloud instances, offering greater flexibility in infrastructure selection and access to energy-efficient computing platforms. The support extends to the entire NOC stack, including its dependent services and databases, with native ARM64 binaries wherever applicable. NOC can also run natively on Apple Silicon Macs, enabling development and testing without x86 emulation.

### Kafka-Only Messaging

The legacy NATS and Liftbridge stack has been fully retired. NOC 26 uses Kafka as its sole inter-service messaging transport, simplifying the architecture and eliminating the need to deploy and maintain legacy components.

### MongoDB 9 Support

NOC 26 advances the database platform to MongoDB 9, modernizing the data storage layer and aligning the platform with the latest MongoDB generation. The upgrade is accompanied by updated database drivers, compatibility improvements, and migration support to ensure a smooth transition from earlier MongoDB versions.

### Flattened Model Architecture

NOC 26 consolidates the model layer into a single flat package. Every model class now lives in its own module under `noc.models` instead of in the per-application `models/` directories and is imported directly, for example `from noc.models.managedobject import ManagedObject`. The hand-maintained model registry is replaced by a loader that discovers and registers the models, each of which declares an explicit, stable model identifier. The per-application prefixes in database table names are removed at the same time, and an upgrade migration renames the tables in place. The applications themselves are unchanged and keep their non-model components.

### Expanded Operating System Support [Draft]

NOC 26 expands operating system support to include Debian 13, Ubuntu 26.04 LTS, and AlmaLinux 9, providing more deployment options across modern Linux environments, from traditional servers to cloud infrastructure.

### Fault Management and Alarm Processing

Alarm handling gains escalation profiles, alarm watching, alarm-action APIs, service diagnostics, and additional ETL mappings. These improvements extend the tools available for managing alarms and analyzing service health.

The legacy MongoDB event models are retired. Event data is served from ClickHouse: the event views, reports, and alarm event counts query ClickHouse directly, and the `./noc events show`, `./noc events reclassify`, and `./noc events export` subcommands, which read the legacy MongoDB collections, are removed. No migration is required.

### Expanded Network Device and Vendor Support

NOC 26 adds and improves support for a broad range of network equipment, including BDCOM, D-Link, Juniper, HP/Aruba, Eltex, QTECH, Maipu, Cisco, and ODU devices. Updates cover interface discovery, device-specific events, configuration processing, and additional hardware capabilities.

### Device Adapter CLI Utilities

A new `./noc adapter` command family helps with device adapter development. `./noc adapter mangle <name>` prints the flat adapter directory name for a profile name (e.g. `./noc adapter mangle 3Com.4500` → `_3com__4500`), so custom adapter directories are always named exactly as the profile and script loaders expect.

### Fully Typed Device Adapters

NOC 26 makes device adapters fully typed. Every script inherits from a dedicated base class that declares its interface and return type, so the IDE and type checkers validate script output while you write it. Mistakes are caught at development time instead of in production, code reviews are faster, and typed scripts are easier to maintain and refactor. Writing a new adapter script or updating an existing one takes only a few lines — see the documentation for the current script conventions.

### Authentication and Security Enhancements

New capabilities include mutual TLS (mTLS), API-key authorization, protection against repeated failed login attempts, and forced password changes. Authentication and secret management have also been refined.

### Proactive Dependency Security

NOC 26 introduces routine vulnerability scanning of project dependencies. Identified vulnerabilities are reviewed and addressed promptly, helping keep dependencies up to date and reduce exposure to known security issues.

### Deployment and Packaging Modernization

NOC 26 streamlines installation and development workflows, introduces `uv`-based package installation, builds Docker images for individual release tags, and drops support for obsolete operating system versions.

## Breaking Changes

### Device Profile Pager Configuration

Device profiles must define pager handling with `pattern_more` as a list of `(pattern, command)` pairs. Check custom device profiles for `command_more` declarations or string/bytes values assigned directly to `pattern_more` and update them before upgrading; profile loading now raises `RuntimeError` for these legacy forms.

Before:

```python
class Profile(BaseProfile):
    pattern_more = rb"^--More--"
    command_more = b" "
```

After:

```python
class Profile(BaseProfile):
    pattern_more = [(rb"^--More--", b" ")]
```

### Device Profile Binary Attributes

Custom device profiles must define the following attributes with `bytes` values:

- `command_submit`
- `pattern_username`
- `pattern_password`
- `pattern_super_password`
- `pattern_prompt`
- `pattern_unprivileged_prompt`
- `pattern_syntax_error`
- `pattern_operation_error`
- `username_submit`
- `password_submit`
- `command_super`

The optional attributes `pattern_super_password`, `pattern_unprivileged_prompt`, `pattern_syntax_error`, `pattern_operation_error`, `username_submit`, `password_submit`, and `command_super` may remain `None`. Check custom profiles and prefix string values with `b`, as shown here:

```python
command_submit = b"\n"
```

Text values are no longer converted automatically and are incompatible.

### Dynamic Dashboard Templates Movement

Built-in dynamic dashboard templates have moved into the web application. If you have custom dynamic dashboard templates, move them from `<custom root>/templates/ddash` to
`<custom root>/services/web/apps/pm/ddash/templates`.

### Card Backend Moved to the Web Service

The card backend is now part of the web service. Move custom card classes from `<custom root>/services/card/cards` to `<custom root>/services/web/cards`, and move custom card templates from `<custom root>/services/card/templates` to `<custom root>/services/web/cards/templates`. Update custom card imports from `noc.services.card.cards` to `noc.services.web.cards`, and imports of the card API base from `noc.services.card.base` to `noc.services.web.base.card`.

Card configuration parameters have moved to the `web` section. The old `card.language`, `card.alarmheat_tooltip_limit`, and `card.metric_request_interval` names are rewritten to `web.language`, `web.alarmheat_tooltip_limit`, and `web.metric_request_interval` with a deprecation warning; remove the old names before upgrading to NOC 27.

### Device Profiles: Flat Adapter Layout

All device profiles have moved from `sa/profiles/<vendor>/<software>/` to a single-level `adapters/<flat name>/` layout, where the flat name is generated from the profile name: each dot-separated segment is lowercased, every character outside `[a-z0-9]` is replaced with `_` (consecutive runs collapse into one `_`), the segments are joined with `__`, and a leading digit or underscore is prefixed with `_` (`Cisco.IOS` → `adapters/cisco__ios/`, `3Com.4500` → `adapters/_3com__4500/`). See `mangle_profile_name` in `noc.core.profile.names` and `./noc adapter mangle`.

Profile names in the database, UI, and scripts are unchanged; the name-to-module mapping is handled automatically by the profile and script loaders, which now read the profile name from the class rather than deriving it from the directory.

Every profile class must now declare the required `name` attribute (e.g. `name = "Cisco.IOS"`); it is enforced at import time.

The legacy `sa/profiles/<vendor>/<software>/` layout is no longer supported for custom profiles. To migrate an existing custom root, run:

```
./noc fix apply convert_custom_adapters
```

The fix moves each profile to `<custom root>/adapters/<flat name>/`, adds the required `name` attribute to profile classes, and rewrites legacy `noc.sa.profiles.` imports of the moved profiles (and of `Generic`/`Generic.Host`) to the flat `noc.adapters.<flat name>` module paths, as well as legacy `noc.core.adapters.i*` interface module names to their current names. References to other built-in profiles or to unmapped interface modules are not rewritten automatically — they are left in place and reported with a warning, so fix them manually with the help of `./noc adapter mangle`. It is idempotent and safe to rerun after an interrupted conversion.

## Removed

### convert_fm_events Fix

The `convert_fm_events` data fix, recommended by the NOC 23.1 release notes, is removed. FM event data is served from ClickHouse, and the legacy MongoDB event models no longer exist, so the one-time conversion no longer applies. No action is required.

