"""Fixture tests for tools/memory_status_report.py (slice F4a).

Synthetic /proc + /sys trees only — these tests run anywhere, without
a live Verdandi process, root, or a Raspberry Pi. Verdandi's repo test
convention is pytest over tests/test_*.py; these are plain test
functions with asserts, and also run under a bare interpreter through
the __main__ runner at the bottom.
"""

import importlib.util
import json
import os
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
REPORTER = REPO_ROOT / "tools" / "memory_status_report.py"

_spec = importlib.util.spec_from_file_location("memory_status_report", REPORTER)
msr = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(msr)


def _write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)


def make_fixture(tmp):
    """A synthetic Verdandi tree: hub 4242 with child 4243, plus an
    unrelated process 9999 that must never be picked up."""
    proc = Path(tmp) / "proc"
    sysroot = Path(tmp) / "sys"
    _write(proc / "sys/kernel/random/boot_id",
           "11111111-2222-3333-4444-555555555555\n")
    _write(proc / "meminfo",
           "MemTotal:       16384000 kB\nMemAvailable:    8192000 kB\n")
    _write(proc / "pressure/memory",
           "some avg10=0.00 avg60=0.00 avg300=0.00 total=12345\n"
           "full avg10=0.00 avg60=0.00 avg300=0.00 total=6789\n")
    _write(sysroot / "class/thermal/thermal_zone0/temp", "45000\n")

    def proc_entry(pid, ppid, cmdline, rss_kib, children=()):
        base = proc / str(pid)
        _write(base / "status",
               "Name:\tpython3\nPPid:\t%d\nVmRSS:\t%d kB\n" % (ppid, rss_kib))
        (base / "cmdline").parent.mkdir(parents=True, exist_ok=True)
        (base / "cmdline").write_bytes(cmdline.replace(" ", "\0").encode() + b"\0")
        tid = base / "task" / str(pid)
        tid.mkdir(parents=True, exist_ok=True)
        _write(tid / "children", " ".join(str(c) for c in children))

    proc_entry(4242, 1, "python3 -u nervous_system.py serve", 100000,
               children=(4243,))
    proc_entry(4243, 4242, "python3 -u telegram_bridge.py", 50000)
    proc_entry(9999, 1, "python3 unrelated.py", 7000)
    # One DRM fdinfo client on the hub, duplicated across two fds.
    for fd in ("3", "4"):
        _write(proc / "4242/fdinfo" / fd,
               "drm-client-id:\t7\ndrm-total-memory:\t2048 kB\n")
    return proc, sysroot


def test_status_shape_and_estimates(tmp_path):
    proc, sysroot = make_fixture(tmp_path)
    status, error = msr.build_status(str(proc), str(sysroot), pid=4242)
    assert error is None
    assert status["schema_version"] == "1.0"
    assert status["producer"] == "verdandi-memory-status-reporter"
    assert status["snapshot_flags"] == ["approximate"]
    assert status["source_sequence"] == status["sampled_at_monotonic_ms"]
    assert status["boot_id"] == "11111111-2222-3333-4444-555555555555"
    assert status["field_count"] <= 64
    by_pid = {p["pid"]: p for p in status["processes"]}
    assert set(by_pid) == {4242, 4243}
    assert by_pid[4242]["resident_estimate_bytes"] == 100000 * 1024
    assert by_pid[4242]["resident_estimate_is_estimate"] is True
    assert status["tree_resident_estimate_bytes"] == 150000 * 1024
    assert status["tree_resident_estimate_is_estimate"] is True


def test_platform_observations_labelled_and_separate(tmp_path):
    proc, sysroot = make_fixture(tmp_path)
    status, _ = msr.build_status(str(proc), str(sysroot), pid=4242)
    obs = status["platform_observations"]
    assert obs["host_mem_available_bytes"] == {
        "value": 8192000 * 1024, "source": "/proc/meminfo"}
    assert obs["host_mem_total_bytes"]["value"] == 16384000 * 1024
    assert obs["host_memory_pressure_psi"]["source"] == "/proc/pressure/memory"
    assert obs["host_soc_temp_millicelsius"]["value"] == 45000
    # Platform bytes are never folded into the tree estimate.
    assert status["tree_resident_estimate_bytes"] == 150000 * 1024


def test_fdinfo_deduped_by_client(tmp_path):
    proc, sysroot = make_fixture(tmp_path)
    status, _ = msr.build_status(str(proc), str(sysroot), pid=4242)
    hub = {p["pid"]: p for p in status["processes"]}[4242]
    assert len(hub["drm_clients"]) == 1
    assert hub["drm_clients"][0]["drm_client_id"] == "7"
    assert hub["drm_clients"][0]["drm-total-memory"] == 2048 * 1024


def test_discovery_finds_tree_root(tmp_path):
    proc, sysroot = make_fixture(tmp_path)
    status, error = msr.build_status(str(proc), str(sysroot), pid=None)
    assert error is None
    assert status["root_pid"] == 4242


def test_no_process_is_honest_error(tmp_path):
    proc = Path(tmp_path) / "proc"
    (proc / "sys/kernel/random").mkdir(parents=True)
    status, error = msr.build_status(str(proc), str(Path(tmp_path) / "sys"))
    assert status is None
    assert "no Verdandi process found" in error


def test_missing_pid_is_honest_error(tmp_path):
    proc, sysroot = make_fixture(tmp_path)
    status, error = msr.build_status(str(proc), str(sysroot), pid=31337)
    assert status is None
    assert "not readable" in error


def test_declared_absences_and_empty_refusals(tmp_path):
    proc, sysroot = make_fixture(tmp_path)
    status, _ = msr.build_status(str(proc), str(sysroot), pid=4242)
    assert status["refusals"] == []
    assert status["refusal_capability"] == "absent_no_memory_admission"
    joined = " ".join(status["declared_absences"])
    for needle in ("boot_generation", "pressure_rung", "byte_class",
                   "op_rate", "gpu circuit", "action-layer"):
        assert needle in joined, needle
    # No schema field Verdandi cannot know is silently present.
    for forbidden in ("pressure_rung", "boot_generation",
                      "controller_generation", "freshness_window_ms",
                      "pending_retire_bytes", "circuit_state"):
        assert forbidden not in status


def test_classify_refusal_unknown_category():
    refusal = {"schema_version": "1.0", "category": "brand_new_thing",
               "reason": "native reason, verbatim: xyzzy",
               "retry_category": "terminal", "policy_generation": 3}
    out = msr.classify_refusal(refusal)
    assert out["category"] == "state_error"
    assert out["reason"] == "native reason, verbatim: xyzzy"
    assert out["retry_category"] == "terminal"
    assert out["policy_generation"] == 3


def test_classify_refusal_known_category_unchanged():
    refusal = {"schema_version": "1.0", "category": "exceeds_headroom",
               "reason": "MA_PP_ERR_OVER_CAP", "retry_category": "terminal",
               "policy_generation": 1, "requested_bytes": 10,
               "granted_bytes": 0}
    assert msr.classify_refusal(refusal) == refusal


def test_accepts_schema_version():
    assert msr.accepts_schema_version({"schema_version": "1.0"}) is True
    assert msr.accepts_schema_version({"schema_version": "1.7"}) is True
    assert msr.accepts_schema_version({"schema_version": "2.0"}) is False
    assert msr.accepts_schema_version({"schema_version": "9.9"}) is False
    assert msr.accepts_schema_version({}) is False
    assert msr.accepts_schema_version("1.0") is False


def test_cli_emits_json(tmp_path):
    proc, sysroot = make_fixture(tmp_path)
    run = subprocess.run(
        [sys.executable, str(REPORTER), "--pid", "4242",
         "--proc-root", str(proc), "--sys-root", str(sysroot)],
        capture_output=True, text=True)
    assert run.returncode == 0, run.stderr
    status = json.loads(run.stdout)
    assert status["schema_version"] == "1.0"
    assert status["root_pid"] == 4242


def test_cli_no_process_exit_2(tmp_path):
    proc = Path(tmp_path) / "proc"
    (proc / "sys/kernel/random").mkdir(parents=True)
    run = subprocess.run(
        [sys.executable, str(REPORTER), "--proc-root", str(proc),
         "--sys-root", str(Path(tmp_path) / "sys")],
        capture_output=True, text=True)
    assert run.returncode == 2
    assert "no Verdandi process found" in run.stderr


if __name__ == "__main__":
    import tempfile
    import traceback

    failures = 0
    for name, fn in sorted(list(globals().items())):
        if name.startswith("test_") and callable(fn):
            try:
                if fn.__code__.co_argcount:
                    with tempfile.TemporaryDirectory() as td:
                        fn(Path(td))
                else:
                    fn()
                print("PASS", name)
            except Exception:
                failures += 1
                print("FAIL", name)
                traceback.print_exc()
    sys.exit(1 if failures else 0)
