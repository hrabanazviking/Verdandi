# Sága's research and improvement ideas

**Sága | RuneForgeAI Research Skald**

Cumulative daily repository-specific proposals. These are suggestions from review, not implemented changes or executed tests. A date with no new qualifying proposal is not a statement about repository quality. Source revisions are identified where the original review recorded them.

## 2026-12-16

Head `32819c43`; scope: nervous_system.py; conversation_logger.py; reactor.py.

1. _feed_lock_write: inject sync abstraction; simulate unavailable fdatasync.
2. _rotate_feed_if_needed: verify replay across rotations for exact order and no duplicates.
3. RingBuffer: expose oldest cursor and eviction count to distinguish silence from gaps; overfill fixture.
4. _validate_subscribe: table-test optional field types and empty values; confirm readable diagnostics.
5. NerveHub: compare joint delivery traces for two local subscribers.
6. _pid_is_hub: isolate process identity from socket liveness; mock reused PID.
7. _write_json_atomic: sync parent where supported; simulate interrupted replacement.
8. _read_current_file: distinguish absent from corrupt state; check diagnostics for both.
9. _parse_timestamp: normalize offsets so same instant ranks identically; test dual zones.
10. _apply_focus: assert section/directive labels stay aligned across focus settings.

## 2026-12-17

1. In reactor._read_all_entries, add a streaming bounded-tail path when only recent context is needed; compare against full scans at the same history bounds.
2. In reactor.react, use explicit blocker IDs when matching resolution so identical labels in two sessions stay distinct; test two concurrent blockers.
3. In reactor._parse_timestamp, associate normalized UTC with the record and preserve the original timezone for display; test equivalent offset timestamps.
4. In reactor.react, inject a clock for stale-session detection; cover exactly 3,600 seconds and just beyond.
5. In reactor._apply_focus, enumerate focus names from one table shared with the CLI; test each accepted name produces the expected section set.
6. In conversation_logger._read_current_file, preserve non-object corruption status separately from absent sessions; check both return distinct diagnostics.
7. In conversation_logger._nerve_fire, surface a delivery code separately from confirmed append so callers can retry delivery without replaying local writes; test a stub notifier failure.
8. In conversation_logger._write_json_atomic, test previous state remains readable after a write interruption using a mock writer and temp directory.
9. At context_injector log-end --duration, reject negative duration before logging; assert no event produced.
10. At context_injector show/recent, add JSON output to avoid parsing human prose; assert event order and IDs match both representations.

## 2026-12-18

1. `autobiography.py record_chapter`: preserve a stable citation key alongside mutable ordering; check reorder.
2. `chapters`: explicit documented handling of zero and negative limits; table-test values.
3. `material`: report age of selected records; inject clock and compare stale/fresh.
4. `context_injector.py main`: surface which supported loader was selected without local paths; test both.
5. `conversation_logger.py _write_json_atomic`: document interruption behavior; simulate replacement refusal.
6. `_timestamp`: version time formatting contract; verify UTC read/write equivalence.
7. `_update_current`: test delayed older events cannot regress current state.
8. `game_worlds.py _dig`: distinguish missing fields from JSON null; test inverse cases.
9. `_poll_manual`: add observed-versus-assumed status marker; compare absent/manual inputs.
10. `register_game`: provide explicit duplicate disposition; test unchanged and changed registration.

## 2026-12-19

Default branch `main` at [`11e2c8584581`](https://github.com/hrabanazviking/Verdandi/tree/11e2c858458129e93f4cf84570b619303edd1173); active.

1. `WorldEntry.to_dict`: add golden export examples for each reality classification; verify round trips preserve classification.
2. `WorldRegistry.unregister`: expose a named no-op for absent worlds so batch cleanup stays idempotent; test repeated removal.
3. `WorldRegistry.worlds_of_kind`: report a stable capability-aware view for UI consumers; compare insertion orders.
4. `WorldRegistry.assert_no_bleed`: exercise mixed representations with synthetic world IDs to prove classification is preserved across contexts.
5. `mood_work._pearson`: test constant inputs, single pair, and unequal vectors; explicitly report unavailable correlation.
6. `mood_work._band`: check values immediately below, at, and above every boundary; avoid hidden categorization changes.
7. `MoodWork.finish`: document terminal-state retry semantics; test a duplicate submission without changing the recorded outcome.
8. `MoodWork._quarantine_corrupt`: retain a collision-safe diagnostic identifier without exposing note data; test successive invalid files.
9. `game_worlds._poll_statefile`: report age from configured evidence time rather than presentation time; test a frozen synthetic file.

## 2026-12-20

Default branch `main` at [`11e2c8584581`](https://github.com/hrabanazviking/Verdandi/tree/11e2c858458129e93f4cf84570b619303edd1173); active.

1. `EirPipeline.run`: distinguish unselected stages from stages that ran and returned an empty summary, allowing callers to compare runs without guessing; test both paths with stub stages.
2. `EirPipeline.run`: capture one UTC-aware run timestamp and explicitly label timezone in serialized summaries; test equivalent clocks configured in two local zones.
3. `EirPipeline._should_run`: flatten the resolved check map once per run to avoid re-scanning all layers for each stage; verify duplicate and empty layer cases keep the same selection.
4. `EirPipeline.run`: distinguish unique executed checks from duplicated entries when reporting planned check count; submit the same check under two layers and verify one stage invocation.
5. `EirPipeline.run`: snapshot caller-supplied active-check lists for a stable historical record; mutate the input after completion and verify the logged plan remains unchanged.

## 2026-12-21

Default branch `main` at [`11e2c8584581`](https://github.com/hrabanazviking/Verdandi/tree/11e2c858458129e93f4cf84570b619303edd1173); active.

1. EirPipeline._get_mimir: add explicit context-manager lifetime for the cached connection, so CLI and test users do not depend on garbage collection; verify exiting closes it and a new pipeline can reopen.
2. EirPipeline._get_muninn: inject a testable backend factory to exercise dependency loading and constructor errors without installing optional services; compare successful and failing stubs.
3. EirPipeline._get_huginn: make retry cadence explicit for unavailable optional backend setup during one pipeline run; verify two accessors share the same run-level attempt and a later run can retry.
4. EirPipeline.run: validate externally supplied check names at the planner boundary so a typo is distinguishable from an intentionally unselected check; test a name outside the known registry.
5. EirPipeline.run: record whether effort selection was explicit or configuration-derived for better routine comparison; call both branches with equal effort and verify equal plan with distinct origin fields.

## 2026-12-22

Default branch `main` at [`11e2c8584581`](https://github.com/hrabanazviking/Verdandi/tree/11e2c858458129e93f4cf84570b619303edd1173); active.

1. EirConfig: validate max_backups against a nonnegative integer contract before the rotation loop; check negative, zero, and ordinary configuration values.
2. EirPipeline.backup: introduce a collision-free generation suffix when two backup runs start within the same timestamp second, preventing a previous snapshot from being overwritten; use a fixed clock and two synthetic databases.
3. EirPipeline.backup: separately report skipped absent database versus successfully copied database and path alias, so the backup list's absence has an explanation; verify all three dispositions with local fixtures.
4. EirPipeline._rotate_backups: continue reporting individual unlink failures rather than obscuring completed backups with one exception; inject a benign unlink failure and check that the remaining verified snapshots still appear in the result.
5. EirPipeline.close: ensure a failure in closing one backend does not prevent attempts to close the others, with distinct error diagnostics; use mock handles where the first close raises.
6. EirConfig: evaluate default home-derived paths at config instantiation rather than import time so synthetic configuration roots can be isolated across test runs; check two successive temporary home environments without reimporting the module.
7. pyproject.toml: add a wheel-only CLI entry point smoke test to check that the declared heartbeat package resolves outside a source checkout; install a test wheel in a disposable isolated environment and run help without starting services.

## 2026-12-23

Default branch `main` at [`11e2c8584581`](https://github.com/hrabanazviking/Verdandi/tree/11e2c858458129e93f4cf84570b619303edd1173); active.

1. CheckSeverity comparisons: reconcile the ordering stated in the documentation with UNKNOWN's actual special low rank, preserving the explicit worst_severity treatment of unknown-only observations; table-test all severity pairs and empty/all-unknown aggregates.
2. CheckSeverity.__lt__: return NotImplemented for operands outside the enum rather than indexing the ordering dictionary with arbitrary values; verify unrelated types produce standard comparison behavior.
3. CheckResult.from_dict: distinguish an unrecognized serialized severity from absent severity and make version skew diagnosable with a stable reason; test a future-level fixture without discarding valid siblings.
4. CheckResult.to_dict/from_dict: make snapshot ownership explicit for nested details and sub-results; mutate a synthetic serialized details list and verify a historical result is unaffected.
5. BaseCheck.check: enforce the result interface centrally with a clear unknown diagnostic for a stub that produces the wrong return shape, rather than reporting a misleading attribute failure; test an incorrect return and a proper unknown result.
6. heartbeat/signals.py SignalHandler.install: guard SIGHUP availability alongside optional user signals; use a fake platform signal namespace and assert the supported subset is installed.
7. SignalHandler.install: make partial installation rollback deterministic if registration fails after earlier signals were installed; test an injected third-registration exception that restores the first two.
8. SignalHandler._handle_reload and sibling handlers: defer logging to the normal event loop to match the no-I/O handler contract; call the handler against a logger stub and check that it only changes the flag.
9. heartbeat/paths.py resolve_paths: explicitly document and test the discrepancy between advertised XDG priority and the existing legacy-state override; cover simultaneous explicit XDG configuration and a synthetic legacy directory.
10. heartbeat/paths.py _xdg_runtime_dir: choose a portable fallback when the platform lacks os.getuid rather than failing path resolution; table-test Linux-like and non-POSIX platform stubs in a disposable directory.

## 2026-12-24

Default branch `main` at [`11e2c8584581`](https://github.com/hrabanazviking/Verdandi/tree/11e2c858458129e93f4cf84570b619303edd1173); active.

1. heartbeat/prometheus.py Metric.render: use the Prometheus label escaping rules for quotes, backslashes and newlines instead of interpolating raw labels, preserving parseable diagnostics; round-trip synthetic check labels through an exposition parser.
2. heartbeat/prometheus.py MetricsRegistry.update_from_state: assemble a complete snapshot before publishing it so simultaneous scrapes cannot mix pulse generations or encounter iteration during dict mutation; use a threaded fake writer and reader with two distinct complete fixtures.
3. heartbeat/prometheus.py MetricsRegistry.update_from_state: remove or mark absent label series when a resource prediction or check disappears from the latest complete state, avoiding obsolete gauges; scrape synthetic states first containing and then omitting the same resource.
4. heartbeat/prometheus.py Metric: declare metric type per descriptor, rather than rendering every metric as a gauge; validate the pulse total's exposition and retain gauges for current resource/state readings.
5. heartbeat/prometheus.py PrometheusExporter.__init__: attach each registry to its own server handler rather than mutating one class-level registry shared by all exporters; create two in-memory handler fixtures with different scores and verify independence.
6. heartbeat/prometheus.py PrometheusExporter.start/stop: publish readiness/failure explicitly and synchronize lifecycle so a stop requested before server initialization still closes it; use a stub server constructor blocked until stop is requested.
7. heartbeat/prometheus.py MetricsRegistry.update_from_state: normalize severity enum values through one extraction routine rather than dispatching directly on the retrieved property; compare equivalently represented synthetic dict and result-object inputs.
8. heartbeat/actions/base.py BaseAction.should_trigger: derive cooldown from elapsed monotonic time, independent of wall-clock corrections, and represent the never-run case explicitly; fake two clock jumps surrounding one recorded run.
9. heartbeat/actions/base.py BaseAction.execute: store a failed exception result as the most recent action result just as successful and dry-run outcomes are stored; exercise a no-op stub that raises after a successful first execution.
10. heartbeat/actions/base.py BaseAction.should_trigger: define an explicit structured cooldown target distinct from the first 50 characters of diagnostic prose, so report wording does not accidentally merge separate cases; use abstract no-op action contexts with equal prefixes and different fixture target IDs.

## 2026-12-25

Default branch `main` at [`11e2c8584581`](https://github.com/hrabanazviking/Verdandi/tree/11e2c858458129e93f4cf84570b619303edd1173); active.

1. HeartbeatConfig.load/reload: construct and validate a candidate configuration off to the side before publishing a complete snapshot, because current load resets the public state before parsing; use a fake reader paused mid-parse and verify old or new whole snapshots only.
2. HeartbeatConfig._load_yaml: assert that the decoded root and known nested sections are mappings before deep merging; preserve established defaults or the prior revision on malformed input; test YAML scalar, list and a valid nested dictionary.
3. HeartbeatConfig._apply_env_overrides: explicitly distinguish accepted true/false spellings from typos instead of mapping all unrecognized strings to false, preserving intended boolean settings; table-test yes/no and malformed strings.
4. HeartbeatConfig._apply_env_overrides: record an override as applied only after successful conversion, keeping invalid-setting diagnostics separate from effective source; inject an invalid integer and compare the reported source with its effective value.
5. HeartbeatConfig._apply_env_overrides: parse documented list fields as typed structured lists rather than replacing them with raw environment strings; test a synthetic two-item list, empty list and non-list input.
6. HeartbeatConfig._load_yaml_minimal: return a structured unsupported-syntax diagnostic when complex YAML cannot be represented by the fallback parser; verify an ordinary simple scalar and a harmless nested list configuration.
7. HeartbeatConfig.get: return owned compound values, or provide a clearly read-only API for them, so modifying a returned list cannot implicitly change runtime configuration; mutate a synthetic returned list and re-read.
8. HeartbeatConfig.reload: clear or replace raw-file provenance on successful defaults-only load, so removal of the configuration file does not retain old file-source status; test a disposable config file followed by its removal.
9. HeartbeatConfig.set: reject traversing through existing scalar values rather than implicitly replacing a scalar with a mapping, avoiding unintended schema changes; test a synthetic dot path with a scalar in its middle.
10. HeartbeatConfig.load: validate the relationship between warning and critical thresholds and finite interval values before accepting a config generation; table-test reversed levels, NaN and a valid ordinary configuration without real device checks.

## 2026-12-26

Default branch `main` at [`11e2c8584581`](https://github.com/hrabanazviking/Verdandi/tree/11e2c858458129e93f4cf84570b619303edd1173); active.

1. LinearRegression.fit: validate matched input lengths before sums and paired products, so a mismatched series cannot yield a plausible invalid forecast; test unequal arrays in both directions.
2. LinearRegression.fit: center time and value variables before accumulation to reduce cancellation when large timestamps differ by small amounts; compare shifted and unshifted synthetic linear series.
3. LinearRegression.fit/predict_future: retain calculation precision internally and round only for presentation so a small genuine slope does not become zero; test a shallow trend near the display precision boundary.
4. AnomalyDetector.__init__: validate a positive integer window and finite positive threshold before iterating, preventing accidental zero-length windows; test zero, fractional, nonfinite and valid values.
5. AnomalyDetector.detect: expose unavailable/insufficient-window count separately from an observed absence of anomalies; test a series shorter than the configured window and an adequately observed constant series.
6. CapacityPredictor.predict_exhaustion: fit elapsed observation time from timestamp records rather than assuming evenly spaced pulses, so missing samples do not distort day estimates; compare irregular and regular schedules from identical underlying trends.
7. CapacityPredictor.predict_exhaustion: explicitly report already-at-threshold status before extrapolation, keeping current threshold violation distinct from future crossing; test histories ending below, at and above the threshold.
8. UrdrCheck._check_cron: distinguish no configured jobs from failed or unavailable crontab inspection, avoiding false configuration advice; check empty successful command, timeout, and nonzero command status.
9. UrdrCheck._check_cron: classify variable-assignment lines and recognized scheduling shorthands explicitly rather than treating all sufficiently long lines as jobs; use a static fixture with environment declarations, comments and standard jobs.
10. UrdrCheck._check_systemd: distinguish partial availability from both services active and no installed service evidence, allowing visible status for one unavailable component; compare stub outputs representing each condition.

## 2026-12-27

Default branch `main` at [`11e2c8584581`](https://github.com/hrabanazviking/Verdandi/tree/11e2c858458129e93f4cf84570b619303edd1173); active.

1. heartbeat/paths.py _xdg_state_home/_xdg_config_home/_xdg_cache_home: require absolute XDG override paths or select the documented default with a diagnostic, avoiding working-directory-dependent state lookup; test relative and absolute synthetic values.
2. heartbeat/paths.py resolve_paths: expand a literal tilde in the explicit home override consistently or document and reject it, so two common forms of the same configured path cannot silently diverge; check a fabricated home directory and override.
3. heartbeat/paths.py resolve_paths: make the development-directory fallback opt-in when a user explicitly configures an XDG state directory that has not yet been created, preventing an unrelated checkout from unexpectedly replacing the chosen root; test absent explicit state and existing synthetic development directory.
4. heartbeat/paths.py get_platform_info: report the platform-detection source alongside each classification, making contradictory recognizers diagnosable where platform signals overlap; table-test invented WSL, Pi and generic fixtures.
5. heartbeat/paths.py _is_pi: tolerate an unreadable or non-decodable model descriptor as unknown platform evidence, not an import-time exception; inject a generic I/O error and malformed text into the synthetic probe.
6. heartbeat/paths.py reset_paths/resolve_path: publish a fully constructed replacement cache under a synchronization boundary rather than clear then repopulate shared state, preserving a coherent path snapshot under concurrent readers; use barrier-controlled fixture threads.
7. heartbeat/paths.py resolve_path: distinguish path-valued configuration keys from platform metadata keys instead of attempting Path conversion on an accidental Boolean lookup; test a valid path, known metadata name and unknown name.
8. heartbeat/paths.py ensure_dirs: report the failed named directory role with a chained filesystem error when directory creation fails midway, helping diagnose configuration without discarding prior creation state; use a fake directory creator refusing one role.

## 2026-12-28

Default branch `main` at [`3c518a6f6bec`](https://github.com/hrabanazviking/Verdandi/tree/3c518a6f6becb614ffbba86f73fba7fee5673c3b); active.

Proposal-only review by Sága | RuneForgeAI Research Skald. Scope: heartbeat/actions/base.py, heartbeat/prometheus.py, prior SAGA_IDEAS.md.

1. heartbeat/actions/base.py BaseAction.execute: separate admission reservation and action execution so competing calls for the same synthetic cooldown identity cannot both run; prove with barrier-synchronized harmless stub actions.
2. heartbeat/actions/base.py ActionResult.to_dict: return owned nested details and target lists rather than references to active result, preventing reporting code from mutating recorded outcomes; edit a fabricated exported dictionary and verify original.
3. heartbeat/actions/base.py register_action: reject duplicate action registry names unless explicit replacement policy permits it, avoiding silent shadowing; register harmless synthetic classes with identical names.
4. heartbeat/actions/base.py BaseAction.should_trigger: validate configured severity before indexing the ordered enum list and emit contextual diagnostics for unsupported values; test fabricated bad and valid enum configuration.
5. heartbeat/prometheus.py Metric.set: verify supplied label keys exactly match the declared schema (rather than silently empty or ignoring unexpected fields); test missing, extra and complete synthetic labels.
6. heartbeat/prometheus.py MetricsRegistry.update_from_state: normalize missing/non-numeric health fields to explicit unknown observation rather than failed conversion or fabricated zero confidence; compare null, invalid and finite synthetic values.
7. heartbeat/prometheus.py MetricsHandler.do_GET: distinguish exporter-liveness from latest heartbeat availability and age; inspect a fixture with initialized registry but no pulse, then a stale and recent fake-clock observation.

Limitations: Prior exporter snapshot, label escaping, lifecycle and cooldown-clock ideas excluded; no daemon execution.

## 2026-12-29

Default branch `main` at [`b42a11c7b1a4`](https://github.com/hrabanazviking/Verdandi/tree/b42a11c7b1a406f6eaf443b0a03de5d0babc1c0d); active.

Proposal-only review by Sága | RuneForgeAI Research Skald. Scope: Code: heartbeat/checks/{base,eir,mimir}.py and heartbeat/config.py; prior ledger; heartbeat/checks/huginn.py.

1. heartbeat/checks/base.py BaseCheck.detail_message: select severity from actually present issue levels rather than assuming warning whenever no critical exists; handle unknown-only and ok-only input without StopIteration. Table-test all levels and mixed examples.
2. heartbeat/checks/eir.py EirCheck._perform_check: report each probe's unavailable state and return UNKNOWN if no applicable measurements are obtained, rather than all checks passing. Stub all missing, one missing, warning and healthy cases.
3. heartbeat/checks/eir.py EirCheck._read_cpu_temp: select thermal zone by typed CPU label and documented fallback rather than first arbitrary thermal zone. Mock GPU-first and CPU-second sysfs trees.
4. heartbeat/checks/eir.py EirCheck._read_ram: distinguish absent MemAvailable from measured zero, using documented fallback or unavailable result. Test mock meminfo with omitted, zero and valid fields.
5. heartbeat/checks/eir.py EirCheck._read_pi_throttle: parse the documented hexadecimal flag value, distinguish zero current throttling from historical flags and malformed output. Table-test inert command results only.
6. heartbeat/checks/mimir.py MimirCheck._check_mimir_db: derive integrity severity from PRAGMA result rather than recording it while returning DB OK; stub healthy and corruption-indicating result strings.
7. heartbeat/checks/mimir.py MimirCheck._check_mimir_db: distinguish unavailable/missing table from measured zero count and retain partial total coverage. Use disposable empty DB and synthetic expected-schema DB.
8. heartbeat/checks/mimir.py MimirCheck._check_conversation_log: retain the actual last valid parsed timestamp rather than first-five/every-thousand sample timestamp; test 1,002 fabricated events with malformed final row and known preceding timestamp.
9. heartbeat/checks/huginn.py HuginnCheck._perform_check: key per-repository results by canonical path or stable ID, not basename, preventing same-named repositories from overwriting each other in reports. Test two synthetic paths sharing a basename.
10. heartbeat/checks/huginn.py HuginnCheck._scan_for_repos: compare configured ignored paths using normalized path ancestry rather than string prefix; test a skipped directory and similarly named sibling.

Limitations: Static review only; no tests executed or repository changes.


## 2026-12-30

Default branch `main` at [`2bef7486c253`](https://github.com/hrabanazviking/Verdandi/tree/2bef7486c2536bb69535a5d23c5edd428c94163c); public, active.

Proposal-only review by Sága | RuneForgeAI Research Skald. Scope: Static source review: heartbeat/checks/skuld.py, heartbeat/checks/urdr.py, heartbeat/checks/huginn.py; cumulative SAGA_IDEAS.md including Dec 29.

1. **heartbeat/checks/skuld.py LinearRegression.fit** — Center x coordinates and compute covariance directly to avoid cancellation with epoch-sized coordinates.
   - Payoff: Stable small slopes across long timelines.
   - Check: Compare fitted slopes on coordinates near 0 and shifted by 1e12.
2. **heartbeat/checks/skuld.py LinearRegression.fit** — Reject nonfinite sample values before sums and publish typed invalid-data result.
   - Payoff: Prevents meaningless forecasts.
   - Check: NaN, infinity and finite samples.
3. **heartbeat/checks/skuld.py LinearRegression.fit** — Keep full precision for downstream calculations and round only displayed values.
   - Payoff: Preserve slow growth trends.
   - Check: Test small positive slope that rounds to zero at six decimals.
4. **heartbeat/checks/skuld.py AnomalyDetector.__init__** — Validate window integer >=2 and finite positive threshold.
   - Payoff: Avoid empty-window division and impossible anomaly settings.
   - Check: Parameter table with 0, 1, bool, NaN and valid limits.
5. **heartbeat/checks/skuld.py AnomalyDetector.detect** — Represent departure from zero-variance baseline as an explicit change-point class rather than omitting it.
   - Payoff: Detect step changes after flat periods.
   - Check: Constant baseline followed by one changed value.
6. **heartbeat/checks/skuld.py AnomalyDetector.detect** — Maintain rolling sum and centered variance with numerically stable update instead of repeated slice and scans.
   - Payoff: Lower prediction CPU overhead.
   - Check: Compare exact labels against reference at several window sizes on seeded data.
7. **heartbeat/checks/skuld.py CapacityPredictor.predict_exhaustion** — Fit on actual monotonic normalized sample timestamps instead of enumeration and fixed minute cadence.
   - Payoff: Meaningful forecast during gaps and changed schedule.
   - Check: Same usage sequence under one-minute and ten-minute intervals.
8. **heartbeat/checks/skuld.py CapacityPredictor.predict_exhaustion** — Handle current measured usage already at threshold before extrapolation.
   - Payoff: Avoid 'no risk' when already at threshold.
   - Check: Test flat 96%, decreasing 97%, rising 90% with threshold 95.
9. **heartbeat/checks/skuld.py CapacityPredictor.predict_exhaustion** — Use non-rounded estimates for urgency boundaries, rounding only output.
   - Payoff: Avoid threshold changes from presentation rounding.
   - Check: Test horizons 7.01, 7.00, 30.01 and 30.00 days.
10. **heartbeat/checks/skuld.py TrendClassifier.classify** — Validate trend vocabulary and finite nonnegative variability rather than quietly assigning default emotion.
   - Payoff: Unknown inputs remain unknown.
   - Check: Table of invalid trend/negative stability and valid stable trends.

Coverage note: Sampled source only; proposals untested, no code executed.



## 2026-12-31

Default branch `main` at [`3261cce0da18`](https://github.com/hrabanazviking/Verdandi/tree/3261cce0da18fcb5e856d5867b9cda5017ddaf10); public, active.

Proposal-only review by Sága | RuneForgeAI Research Skald. Scope: bounded pinned-source sample and cumulative idea-ledger comparison. No execution.

1. **heartbeat/checks/huginn.py _discover_repos** — Expose counts for explicitly configured paths missing repositories separately from automatic discovery.
   - Payoff: Make watch coverage visible rather than silently ignoring requested entries.
   - Check: Fake valid and nonexistent watch paths.
2. **heartbeat/checks/huginn.py _scan_for_repos** — Track visited resolved directories within discovery depth to skip redundant alias traversals.
   - Payoff: Avoid repeated walks through directory aliases.
   - Check: Temporary tree with symlink aliases and bounded scan.
3. **heartbeat/checks/huginn.py _perform_check** — Distinguish unknown child result from all healthy in summary message.
   - Payoff: Incomplete scan cannot masquerade as clean.
   - Check: Synthetic one unknown and one OK result.
4. **heartbeat/checks/huginn.py _check_repo** — Recognize detached HEAD as its own informational state rather than normal named branch.
   - Payoff: Clarifies why upstream checks are unavailable.
   - Check: Disposable detached and named branch fixtures.
5. **heartbeat/checks/huginn.py _check_repo** — Parse porcelain status with NUL record handling to support unusual filenames and renames.
   - Payoff: Consistent dirty file counts across filenames.
   - Check: Disposable repo with newline filename and rename.
6. **heartbeat/checks/huginn.py _count_unpushed** — Expose whether comparison used configured upstream or fallback tracking ref.
   - Payoff: Interpret status relative to actual evidence.
   - Check: Fake upstream success, origin fallback and unavailable refs.
7. **heartbeat/checks/huginn.py _perform_check** — Record aggregate repositories with stale branches separately from total stale branch count.
   - Payoff: Avoid interpreting repo count as branch count.
   - Check: Two fake repos with multiple stale branches.
8. **heartbeat/checks/huginn.py _check_repo** — Make stale branch warning count threshold separately configurable from age threshold.
   - Payoff: Adjust warning policy to large projects.
   - Check: Fake counts around configured threshold.
9. **heartbeat/checks/huginn.py _scan_for_repos** — Surface skipped permission-error subtree count in scan coverage.
   - Payoff: Operators can see incomplete traversal without requiring additional privileges.
   - Check: Mock inaccessible directory and normal sibling.
10. **heartbeat/checks/huginn.py _check_repo** — Include observation timestamp and local tracking-ref freshness qualification in receipt.
   - Payoff: Avoid confusing offline observations with remote state.
   - Check: Mock two local comparisons with different observation times.

Coverage note: 10 qualifying public proposals; bounded sample, no code changes or tests executed.


## 2027-01-01

Default branch `main` at [`19384355d34f`](https://github.com/hrabanazviking/Verdandi/tree/19384355d34f5a9c6d3fe28ae3d5f408d1159aa0); public, active.

Proposal-only review by Sága | RuneForgeAI Research Skald. Scope: bounded pinned-source sample and cumulative idea-ledger comparison. No execution.

1. **heartbeat/checks/mimir.py MimirCheck._perform_check** — Uniform subsystem summary: Derive primary message from all subresults, including state database and vault checks.
   - Payoff: Prevents healthy message with a divergent worst severity.
   - Check: Fake only state-db critical and only vault warning..
2. **heartbeat/checks/mimir.py MimirCheck._perform_check** — Scoped health count: Label healthy subsystem count and unknown subsystem count separately in summary.
   - Payoff: Avoids equating partially observed subsystem set with complete healthy state.
   - Check: Mock mixed OK and unknown results..
3. **heartbeat/checks/mimir.py MimirCheck._check_mimir_db** — Independent size and integrity observations: Keep critical-size threshold as one finding while allowing bounded integrity observation or explicit skip.
   - Payoff: Preserves evidence under high capacity pressure.
   - Check: Mock oversize database with integrity skipped or available..
4. **heartbeat/checks/mimir.py MimirCheck._check_mimir_db** — Measure full SQLite footprint: Report WAL and SHM sidecar bytes if present separately from main DB bytes.
   - Payoff: Captures write-heavy footprint without counting unknown files.
   - Check: Temporary SQLite fixtures with and without sidecars..
5. **heartbeat/checks/mimir.py MimirCheck._check_mimir_db** — Query budget: Provide separate bounded time budget for integrity/count queries and mark timeout coverage partial.
   - Payoff: Avoids slow diagnostic blocking entire heartbeat.
   - Check: Mock delayed integrity probe and unchanged other observations..
6. **heartbeat/checks/mimir.py MimirCheck._check_conversation_log** — Checkpoint incremental line counting: Cache last counted byte offset with file identity and reset on rotation/truncation; distinguish partial last row.
   - Payoff: Avoids rereading entire growing log each heartbeat.
   - Check: Disposable append, truncation and replacement fixtures..
7. **heartbeat/checks/mimir.py MimirCheck._check_conversation_log** — Parse coverage receipt: Track sampled parse failures separately from total physical line count.
   - Payoff: Makes count and timestamp evidence interpretable.
   - Check: Fixture with blank and malformed sampled rows..
8. **heartbeat/checks/mimir.py MimirCheck._check_nerve_feed** — Freshness classification: Apply declared warning and critical age thresholds to parsed last event with explicit unknown timestamp fallback.
   - Payoff: Makes advertised freshness monitoring actionable.
   - Check: Frozen-time recent, stale and missing timestamp fixtures..
9. **heartbeat/checks/mimir.py MimirCheck._check_nerve_feed** — Record validity count: Accept mapping event rows only and report malformed or nonmapping entries separately.
   - Payoff: Prevents one structurally invalid JSON line obscuring valid earlier events.
   - Check: Mixed list, object and malformed rows fixture..
10. **heartbeat/checks/mimir.py MimirCheck._check_state_db** — Initialization evidence: Separate expected pre-first-pulse missing state from missing state after established history.
   - Payoff: Distinguishes initialization from unexpected loss without recreating files.
   - Check: Synthetic lifecycle flag with absent store before/after first pulse..

Coverage note: 10 qualifying public proposals; bounded sample, no code changes or tests executed.
