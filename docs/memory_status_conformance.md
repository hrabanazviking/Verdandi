# Memory Status Conformance — Verdandi (Strix Study slice F4a)

Producer: `tools/memory_status_report.py` (`verdandi-memory-status-reporter`),
emitting status objects under **MEMORY STATUS SCHEMA v1.0** (slice F1).
Pattern: the read-only reporter proven by F2 (HugrGate) and F3 (SnowFall),
adapted to Verdandi's real surfaces. Branch only; no main integration.

## What Verdandi is, in memory terms

- **Process shape.** The nerve hub is `python3 -u nervous_system.py serve`
  (console scripts `verdandi` / `verdandi-nerve` → `nervous_system:main`;
  `verdandi-heartbeat` → `heartbeat.cli:main`), normally kept alive by
  `nerve_supervise.sh`. There is no systemd unit and no fixed listen port,
  so the reporter discovers the tree root by entry-point cmdline scan
  (`nervous_system`, `heartbeat.cli`, `verdandi-heartbeat`,
  `verdandi-nerve`), or takes an explicit `--pid`. The tree is walked via
  `/proc/<pid>/task/*/children`, hard-capped at 32 processes (§2.8 bound
  declared here, as in F2/F3).
- **Memory-relevant counters that honestly exist.** Per-process RSS in
  `/proc/<pid>/status` (VmRSS) — emitted as `resident_estimate_bytes`,
  labelled an estimate at every appearance. Host MemAvailable/MemTotal
  (`/proc/meminfo`), memory PSI (`/proc/pressure/memory`), SoC temperature
  (`/sys/class/thermal/thermal_zone0/temp`), and the host `boot_id`
  (`/proc/sys/kernel/random/boot_id`, verbatim string) are emitted as
  **labelled platform observations**, never attributed to the process
  tree and never summed with it. Per-client DRM totals are emitted only
  where a process's own `/proc/<pid>/fdinfo` carries `drm-client-id`
  entries the driver attributes to it (deduped by client id); on Mimir
  this is expected to be empty, and empty is what is reported.
- **Eir.** Verdandi's health subsystem (Eir: `heartbeat/checks/eir.py`,
  `verdandi/eir/`) observes host CPU temperature, RAM percent and disk
  percent against configured thresholds, and its action layer
  (`heartbeat/actions/eir_action.py`) can heal e.g. a corrupted database.
  The thresholds are *configuration*, not observations; the heal outcomes
  are *action-layer* results inside the heartbeat process with no
  external status surface. Neither is a memory-admission surface.

## Bounds declared (§2.8)

- Status object: `field_count` = top-level scalar count of the emitted
  JSON object (the F2/F3 definition for a JSON reporter), ≤ 64.
- Process list: the observed process tree only, hard-capped at 32.
- Byte-class table: not emitted (ABSENT, declared). Backends / device
  GUIDs: none.

## Absences declared (§4)

Lease identity (boot/controller generation, owner scope, nonce),
freshness window, the six accounting states other than
`resident_estimate`, pressure rung, byte-class table, reclaim/trim,
fence, retirement, op-rate and circuit counters, and any refusal object
are ABSENT — omitted from the object and named in `declared_absences`
(14 entries). Eir's RAM thresholds are not projected onto a schema
pressure rung; a health-check configuration is not a pressure policy.

## Refusals

Verdandi issues **no memory refusals** — it has no memory-admission
surface. The reporter emits the honest empty form:

```json
"refusals": [],
"refusal_capability": "absent_no_memory_admission"
```

Eir's heal/action refusals, where they occur, are action-layer, are not
memory refusals, and are deliberately **not** reported in the schema
refusal form (see the Verdandi-specific gap in the slice record).
Consumer-side helpers `classify_refusal` / `accepts_schema_version`
implement schema §1/§3 for refusals Verdandi may one day consume:
unknown category → `state_error` with the original `reason` preserved
verbatim; unrecognised major version rejected, never downgraded;
unknown fields ignored.

## F1 checklist (18 items) — self-test

Fixture evidence: `tests/test_memory_status_report.py`, 12 tests over
synthetic /proc + /sys trees (shape/estimate labelling, scope
separation, fdinfo dedupe, discovery, declared absences, missing-process
error, the three refusal rules, CLI JSON + exit-2 legs).
Live leg: **NOT RUN — NO LIVE PROCESS.** At slice time no Verdandi
process was running on Mimir (full /proc cmdline scan; the listeners
present belonged to other services), and no service was started to
create one. The live leg is owed when Verdandi next runs. Reporter
mechanics were proven against a real live process on the VM's real
/proc (exit 0, correct JSON; discovery-negative exit 2).

| # | Item (short) | Result |
|---|---|---|
| 1 | `schema_version "1.0"` on every status/refusal object | **PASS** (fixture) — status emits it; no refusal objects are emitted (empty form), consumer helper preserves it. Live leg NOT RUN |
| 2 | Unknown fields ignored; unknown category → `state_error`, reason preserved | **PASS** (fixture) — implemented + tested. Live leg NOT RUN |
| 3 | Unrecognised major version rejected at admission, never downgraded | **PASS** (fixture) — implemented + tested. Live leg NOT RUN |
| 4 | Bounded/fixed field count; no per-tenant/region/allocation lists | **PASS** (fixture) — field_count ≤ 64 asserted; process list is the observed tree, hard-capped at 32, declared above. Live leg NOT RUN |
| 5 | Lease identity (boot + controller gen + owner scope + nonce) | **N/A — ABSENT, declared** — no lease-carrying surface; boot_id carried verbatim as a string instead |
| 6 | `source_sequence` + `approximate` flag; admission never grants from approximate | **PASS / N/A** (fixture) — both carried on every snapshot; no admission surface exists to grant from it. Live leg NOT RUN |
| 7 | Seven states distinguished, or declared subset with `resident_estimate` labelled | **PASS** (fixture) — declared subset (resident_estimate only), labelled an estimate at every appearance. Live leg NOT RUN |
| 8 | Pending-retire charged until release; cancellation never free memory | **N/A — ABSENT, declared** — no retirement surface |
| 9 | Reclaim credit only on `free_success`/`fence_success` acks | **N/A — ABSENT, declared** — no reclaim surface |
| 10 | `pressure_rung` one of the five schema rungs | **N/A — ABSENT, declared** — omitted, no pressure policy; Eir's RAM thresholds are health configuration, not a rung |
| 11 | Byte classes 8 × 3 views, keyed; **no grand total across views** | **N/A — ABSENT, declared** for the table; **PASS** for the no-grand-total rule — RSS estimates, fdinfo client totals and platform observations are kept as separate labelled evidence sets and never summed |
| 12 | Driver-budget and system-available as two separate inequalities | **N/A — ABSENT, declared** — no admission constraints |
| 13 | Every refusal carries category, verbatim reason, retry_category, policy_generation (+ bytes where known) | **N/A** — no memory refusals are issued; the empty form is emitted honestly, and the consumer helper preserves all these fields on refusals it classifies (fixture-tested) |
| 14 | Refusal composition: first refusal unchanged; memory vs circuit distinguishable by reason | **N/A — ABSENT, declared** — no composition/admission legs |
| 15 | Partial batches report exact prefix in `granted_bytes` | **N/A — ABSENT, declared** — no batch surface |
| 16 | Op-rate: whole-burst deferral with exact `retry_after_ms` | **N/A — ABSENT, declared** — no op-rate budget |
| 17 | GPU circuit opens only on verified wedge, closes on progress + dwell | **N/A — ABSENT, declared** — no GPU circuit |
| 18 | Schema used for reporting/admission only; no actuation | **PASS** — read-only by construction (reads /proc + /sys, writes only stdout; no signals, no config, no service touched). This item's evidence does not depend on a live Verdandi process |

**Counts (fixture evidence): PASS 7 (items 1, 2, 3, 4, 7, 18, plus the
no-grand-total leg of 11; item 6 counted with its PASS leg),
N/A-with-declared-reason 11, FAIL 0. Live-process run: NOT RUN — NO
LIVE PROCESS, owed at Verdandi's next run.**
