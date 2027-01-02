#!/usr/bin/env python3
"""Verdandi memory-status reporter — Strix Study slice F4a.

Emits ONE memory status object conforming to MEMORY STATUS SCHEMA v1.0
(campaign file MEMORY_STATUS_SCHEMA_v1.md, slice F1) for the Verdandi
process tree, following the proven read-only reporter pattern of slices
F2 (HugrGate) and F3 (SnowFall), adapted to Verdandi's real surfaces.

Read-only by construction: this tool only READS /proc and /sys and
writes the JSON status object to stdout. It never signals, configures,
starts, stops, or otherwise actuates any process (schema section 5:
the schema is used for reporting only; no actuation is implied).

Verdandi surfaces this reporter is grounded in (explored 2026-12-21):

- Process shape: the nerve hub is `python3 -u nervous_system.py serve`
  (console scripts `verdandi` / `verdandi-nerve` -> nervous_system:main;
  `verdandi-heartbeat` -> heartbeat.cli:main), normally kept alive by
  nerve_supervise.sh. There is no systemd unit and no fixed listen
  port to discover by, so discovery is by entry-point cmdline scan,
  or by an explicit --pid.
- Eir (heartbeat/checks/eir.py, verdandi/eir/) is Verdandi's health
  subsystem: it observes HOST cpu temperature, RAM percent and disk
  percent against configured thresholds. Those are host platform
  observations and configuration, not per-process memory accounting;
  this reporter emits the host observations it can make itself from
  /proc and /sys, labelled with their sources, and does not restate
  Eir's threshold configuration as an observation.
- Refusals: Verdandi has NO memory-admission surface. Eir's heal
  actions (heartbeat/actions/eir_action.py) can decline or fail at
  the ACTION layer (e.g. an unreadable database heal returns False);
  that is action admission, not memory admission, so the schema
  refusal form stays honestly empty (see docs/memory_status_conformance.md).

Everything Verdandi cannot know is ABSENT from the object and named
in `declared_absences` — never zero-filled into a lie (schema section 2).

Usage:
    python3 tools/memory_status_report.py [--pid PID] [--proc-root PATH]

Exit codes: 0 = status emitted; 2 = no Verdandi process found and no
--pid given (an honest absence, not a fabricated status).
"""

import argparse
import json
import os
import sys
import time

SCHEMA_VERSION = "1.0"
PRODUCER = "verdandi-memory-status-reporter"
TREE_CAP = 32

# Verdandi's own entry points, from pyproject [project.scripts] and the
# supervisor script: the nerve hub module, the heartbeat CLI module,
# and the console-script names as they appear in /proc cmdlines.
ENTRY_MARKERS = (
    "nervous_system",
    "heartbeat.cli",
    "verdandi-heartbeat",
    "verdandi-nerve",
)

DECLARED_ABSENCES = [
    "boot_generation (uint64 lease field, schema 2.2): no lease-carrying "
    "surface exists in Verdandi; the host boot_id is carried verbatim "
    "as a string extension field instead, never fabricated into a uint64",
    "controller_generation / owner_scope / request_nonce (schema 2.2): "
    "no admission lease exists to carry them",
    "freshness_window_ms (schema 2.3): no admission freshness bound exists",
    "accounting states other than resident_estimate (schema 2.4): "
    "virtual_reserved, permission_enabled, first_touched, logically_live, "
    "pending_retire and actually_released have no Verdandi surface; only "
    "the resident_estimate subset is declared, labelled an estimate",
    "pressure_rung (schema 2.5): Verdandi has no memory pressure policy; "
    "Eir's RAM warning/critical thresholds are health-check configuration "
    "for host observations, not a schema pressure rung, and are not "
    "projected onto one",
    "byte_class table (schema 2.6): no byte classes, backends or device "
    "GUIDs exist in Verdandi",
    "reclaim/trim counters (schema 2.7): no reclaim surface exists",
    "fence counters (schema 2.7): no fence surface exists",
    "retirement accounting (schema 2.7): no retirement surface exists",
    "op_rate counters (schema 2.7): no operation-rate budget exists",
    "gpu circuit state (schema 2.7): no GPU admission circuit exists; "
    "Mimir's accelerators are not driven by Verdandi",
    "refusal object fields (schema 3.1): Verdandi issues no memory "
    "refusals; refusals is the honest empty form (see refusal_capability)",
    "eir heal/action outcomes: EirAction heal decisions are action-layer "
    "results inside the heartbeat process with no external status "
    "surface; they are not memory refusals and are not reported here",
    "per-process DRM client totals: emitted only where a process's own "
    "fdinfo carries drm-client-id entries the driver attributes to it; "
    "absent on hosts/processes where the driver exposes none",
]


# --------------------------------------------------------------------------
# /proc + /sys readers (the only inputs; all read-only)
# --------------------------------------------------------------------------

def _read_text(path):
    try:
        with open(path, "r", encoding="utf-8", errors="replace") as fh:
            return fh.read()
    except OSError:
        return None


def _read_status_fields(proc_root, pid):
    text = _read_text(os.path.join(proc_root, str(pid), "status"))
    if text is None:
        return None
    fields = {}
    for line in text.splitlines():
        if ":" in line:
            key, _, rest = line.partition(":")
            fields[key.strip()] = rest.strip()
    return fields


def _parse_kib(value):
    """'  12345 kB' -> bytes int, or None."""
    if not value:
        return None
    parts = value.split()
    try:
        num = int(parts[0])
    except (ValueError, IndexError):
        return None
    if len(parts) > 1 and parts[1] == "kB":
        return num * 1024
    return num


def _cmdline(proc_root, pid):
    raw = _read_text(os.path.join(proc_root, str(pid), "cmdline"))
    if raw is None:
        return ""
    return raw.replace("\0", " ").strip()


def _children(proc_root, pid):
    kids = []
    tasks = os.path.join(proc_root, str(pid), "task")
    try:
        tids = os.listdir(tasks)
    except OSError:
        return kids
    for tid in tids:
        text = _read_text(os.path.join(tasks, tid, "children"))
        if text:
            for tok in text.split():
                try:
                    kids.append(int(tok))
                except ValueError:
                    pass
    return kids


def _ppid(proc_root, pid):
    fields = _read_status_fields(proc_root, pid)
    if not fields:
        return None
    try:
        return int(fields.get("PPid", ""))
    except ValueError:
        return None


def process_tree(proc_root, root_pid, cap=TREE_CAP):
    """Breadth-first process tree rooted at root_pid, hard-capped."""
    order = []
    seen = set()
    queue = [root_pid]
    while queue and len(order) < cap:
        pid = queue.pop(0)
        if pid in seen:
            continue
        seen.add(pid)
        order.append(pid)
        queue.extend(_children(proc_root, pid))
    return order


def discover_root(proc_root):
    """Find a Verdandi process by entry-point cmdline scan.

    Returns the pid of a tree root (a Verdandi process whose parent is
    not itself a Verdandi process), or None. Supervisor shells and this
    reporter's own shell never match: only the entry markers count.
    """
    try:
        entries = [e for e in os.listdir(proc_root) if e.isdigit()]
    except OSError:
        return None
    verdandi_pids = []
    for entry in entries:
        pid = int(entry)
        if pid == os.getpid():
            continue
        cmd = _cmdline(proc_root, pid)
        if cmd and any(marker in cmd for marker in ENTRY_MARKERS):
            verdandi_pids.append(pid)
    if not verdandi_pids:
        return None
    pidset = set(verdandi_pids)
    for pid in verdandi_pids:
        if _ppid(proc_root, pid) not in pidset:
            return pid
    return verdandi_pids[0]


def fdinfo_drm_clients(proc_root, pid):
    """Per-client DRM totals from /proc/<pid>/fdinfo, deduped by
    drm-client-id. Only what the driver itself attributes to this
    process's clients; empty where the driver exposes none."""
    fdinfo_dir = os.path.join(proc_root, str(pid), "fdinfo")
    try:
        fds = os.listdir(fdinfo_dir)
    except OSError:
        return []
    clients = {}
    for fd in fds:
        text = _read_text(os.path.join(fdinfo_dir, fd))
        if not text:
            continue
        entry = {}
        for line in text.splitlines():
            if ":" in line:
                key, _, rest = line.partition(":")
                entry[key.strip()] = rest.strip()
        cid = entry.get("drm-client-id")
        if cid is None:
            continue
        record = clients.setdefault(cid, {"drm_client_id": cid})
        for key, val in entry.items():
            if key.startswith("drm-") and key != "drm-client-id":
                num = _parse_kib(val)
                record[key] = num if num is not None else val
    return [clients[k] for k in sorted(clients)]


def host_platform_observations(proc_root, sys_root):
    """Host-level observations, each labelled with its source. These
    are platform observations about the machine, never attributed to
    the Verdandi process tree."""
    obs = {}
    meminfo = _read_text(os.path.join(proc_root, "meminfo"))
    if meminfo:
        vals = {}
        for line in meminfo.splitlines():
            if ":" in line:
                key, _, rest = line.partition(":")
                num = _parse_kib(rest.strip())
                if num is not None:
                    vals[key.strip()] = num
        if "MemAvailable" in vals:
            obs["host_mem_available_bytes"] = {
                "value": vals["MemAvailable"], "source": "/proc/meminfo"}
        if "MemTotal" in vals:
            obs["host_mem_total_bytes"] = {
                "value": vals["MemTotal"], "source": "/proc/meminfo"}
    psi = _read_text(os.path.join(proc_root, "pressure", "memory"))
    if psi:
        parsed = {}
        for line in psi.splitlines():
            parts = line.split()
            if parts:
                kv = {}
                for tok in parts[1:]:
                    if "=" in tok:
                        k, _, v = tok.partition("=")
                        try:
                            kv[k] = int(v)
                        except ValueError:
                            pass
                parsed[parts[0]] = kv
        if parsed:
            obs["host_memory_pressure_psi"] = {
                "value": parsed, "source": "/proc/pressure/memory"}
    # SoC temperature: the same physical quantity Eir's health check
    # observes on the Pi, read here from the thermal sysfs node and
    # labelled a host platform observation.
    temp_raw = _read_text(os.path.join(
        sys_root, "class", "thermal", "thermal_zone0", "temp"))
    if temp_raw:
        try:
            obs["host_soc_temp_millicelsius"] = {
                "value": int(temp_raw.strip()),
                "source": "/sys/class/thermal/thermal_zone0/temp"}
        except ValueError:
            pass
    return obs


# --------------------------------------------------------------------------
# Status assembly
# --------------------------------------------------------------------------

def build_status(proc_root="/proc", sys_root="/sys", pid=None):
    """Build the schema-v1.0 status object. Returns (status, error):
    exactly one of the two is not None."""
    if pid is None:
        pid = discover_root(proc_root)
        if pid is None:
            return None, ("no Verdandi process found (no --pid given and "
                          "no entry-point cmdline match under %s)" % proc_root)
    if _read_status_fields(proc_root, pid) is None:
        return None, "process %d not readable under %s" % (pid, proc_root)

    sampled_ms = int(time.monotonic() * 1000)
    processes = []
    tree_estimate = 0
    for p in process_tree(proc_root, pid):
        fields = _read_status_fields(proc_root, p)
        if fields is None:
            continue
        rss = _parse_kib(fields.get("VmRSS", ""))
        entry = {
            "pid": p,
            "cmdline": _cmdline(proc_root, p),
            "resident_estimate_bytes": rss,
            "resident_estimate_is_estimate": True,
            "resident_estimate_source": "/proc/<pid>/status VmRSS",
        }
        clients = fdinfo_drm_clients(proc_root, p)
        if clients:
            entry["drm_clients"] = clients
        processes.append(entry)
        if rss:
            tree_estimate += rss

    boot_id = _read_text(os.path.join(
        proc_root, "sys", "kernel", "random", "boot_id"))

    status = {
        "schema_version": SCHEMA_VERSION,
        "producer": PRODUCER,
        "snapshot_flags": ["approximate"],
        "source_sequence": sampled_ms,
        "sampled_at_monotonic_ms": sampled_ms,
        "boot_id": boot_id.strip() if boot_id else None,
        "root_pid": pid,
        "processes": processes,
        "process_count": len(processes),
        "tree_resident_estimate_bytes": tree_estimate,
        "tree_resident_estimate_is_estimate": True,
        "platform_observations": host_platform_observations(proc_root, sys_root),
        "refusals": [],
        "refusal_capability": "absent_no_memory_admission",
        "declared_absences": list(DECLARED_ABSENCES),
    }
    # field_count: top-level scalar fields of this status object
    # (the F2/F3 definition for a JSON reporter; schema bound is 64).
    status["field_count"] = len(status) + 1
    return status, None


# --------------------------------------------------------------------------
# Consumer-side helpers (schema sections 1 and 3)
# --------------------------------------------------------------------------

KNOWN_REFUSAL_CATEGORIES = {
    "stale_lease", "no_snapshot", "forecast_overflow", "exceeds_headroom",
    "byte_class_driver", "byte_class_system", "op_rate", "circuit_open",
    "retirement_refused", "generation_stale", "state_error",
}


def classify_refusal(refusal):
    """Classify a refusal object per schema section 1/3: an unknown
    category is treated as state_error with the original reason string
    preserved verbatim; known categories pass through unchanged."""
    if not isinstance(refusal, dict):
        return {"schema_version": SCHEMA_VERSION, "category": "state_error",
                "reason": "refusal object is not an object"}
    out = dict(refusal)
    if out.get("category") not in KNOWN_REFUSAL_CATEGORIES:
        out["category"] = "state_error"
        # `reason` is preserved exactly as received (never paraphrased).
    return out


def accepts_schema_version(obj):
    """True only for a recognised major version (1.x). An unrecognised
    major version is rejected (state_error at admission), never
    silently downgraded (schema section 1)."""
    if not isinstance(obj, dict):
        return False
    version = obj.get("schema_version")
    if not isinstance(version, str):
        return False
    return version.split(".", 1)[0] == "1"


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Emit one schema-v1.0 memory status JSON for the "
                    "Verdandi process tree (read-only).")
    parser.add_argument("--pid", type=int, default=None,
                        help="root PID of the Verdandi process tree "
                             "(default: discover by entry-point cmdline scan)")
    parser.add_argument("--proc-root", default="/proc",
                        help="procfs root (fixture tests use a synthetic tree)")
    parser.add_argument("--sys-root", default="/sys",
                        help="sysfs root (fixture tests use a synthetic tree)")
    args = parser.parse_args(argv)
    status, error = build_status(proc_root=args.proc_root,
                                 sys_root=args.sys_root, pid=args.pid)
    if error is not None:
        print("memory_status_report: %s" % error, file=sys.stderr)
        return 2
    json.dump(status, sys.stdout, indent=2, sort_keys=True)
    sys.stdout.write("\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
