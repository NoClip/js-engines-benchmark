#!/usr/bin/env python3
"""
Multi-Engine JavaScript Benchmark Runner
Automated High-Precision Performance & Mathematical Parity Suite
"""

import os
import sys
import json
import time
import shutil
import argparse
import subprocess
import statistics
import math
from pathlib import Path
from installer import get_installed_path, install_engine

if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass

BASE_DIR = Path(__file__).parent.resolve()
BENCHMARKS_DIR = BASE_DIR / "benchmarks"
TEMPLATES_DIR = BASE_DIR / "templates"
RESULTS_DIR = BASE_DIR / "results"
ENGINES_CONFIG = BASE_DIR / "engines.json"

PREFIX = "BENCHMARK_OUTPUT:"

def load_engine_registry():
    if not ENGINES_CONFIG.exists():
        print(f"[ERROR] Engine configuration not found: {ENGINES_CONFIG}")
        sys.exit(1)

    with open(ENGINES_CONFIG, "r", encoding="utf-8") as f:
        data = json.load(f)
    return data.get("engines", [])

IS_WINDOWS = os.name == "nt"
# Windows runs a bare name through PATHEXT; mirror that for explicit paths.
EXE_SUFFIXES = [x.lower() for x in os.environ.get("PATHEXT", ".EXE;.CMD;.BAT").split(";") if x] if IS_WINDOWS else []

def _expand_path(raw):
    """Expand ~ and $VAR / %VAR%; resolve relative paths against the suite directory."""
    path = Path(os.path.expandvars(os.path.expanduser(str(raw))))
    return path if path.is_absolute() else BASE_DIR / path

def _as_executable(path):
    """Return the runnable file for path (adding .exe/.cmd/... on Windows), or None."""
    candidates = [path]
    if IS_WINDOWS and path.suffix.lower() not in EXE_SUFFIXES:
        candidates += [path.with_name(path.name + suffix) for suffix in EXE_SUFFIXES]
    for cand in candidates:
        if cand.is_file() and (IS_WINDOWS or os.access(cand, os.X_OK)):
            return cand.resolve()
    return None

def _env_overrides(engine):
    """Env vars that may point at the engine binary: the config's "env" list, then <ID>_PATH and <ID>_BIN."""
    engine_id = engine.get("id", "").upper().replace("-", "_")
    return list(engine.get("env", [])) + [f"{engine_id}_PATH", f"{engine_id}_BIN"]

def check_engine_availability(engine, auto_install=False):
    """Locate an engine binary the same way on Windows, Linux and macOS.

    Order: env override, local .engines/ install, optional auto-install, "command" as a
    path, the config's "paths" candidates, the system PATH, then a --version probe.
    """
    # 1. An explicit environment override wins (e.g. R8_PATH, V8_STANDALONE_PATH).
    for var in _env_overrides(engine):
        value = os.environ.get(var)
        if value:
            found = _as_executable(_expand_path(value))
            if found:
                engine["command"] = str(found)
                return True

    # 2. Already provisioned in the local .engines/<id>/ directory.
    installed = get_installed_path(engine)
    if installed and installed.is_file():
        engine["command"] = str(installed)
        return True

    # 3. Provision the official prebuilt binary when asked to.
    if auto_install and engine.get("install"):
        newly_installed = install_engine(engine)
        if newly_installed and newly_installed.is_file():
            engine["command"] = str(newly_installed)
            return True

    cmd_raw = engine.get("command", "")

    # 4. "command" given as a path (absolute, ~, or relative to the suite).
    if cmd_raw and (os.sep in cmd_raw or "/" in cmd_raw or cmd_raw.startswith("~")):
        found = _as_executable(_expand_path(cmd_raw))
        if found:
            engine["command"] = str(found)
            return True

    # 5. Well-known install locations from engines.json "paths".
    for candidate in engine.get("paths", []):
        found = _as_executable(_expand_path(candidate))
        if found:
            engine["command"] = str(found)
            return True

    # 6. The system PATH (shutil.which honours PATHEXT on Windows).
    found = shutil.which(cmd_raw) if cmd_raw else None
    if found:
        engine["command"] = found
        return True

    # 7. Last resort: the command answers its version flag.
    version_args = engine.get("version_args", [])
    if cmd_raw and version_args:
        try:
            res = subprocess.run([cmd_raw] + version_args, stdout=subprocess.PIPE,
                                 stderr=subprocess.PIPE, timeout=3)
            if res.returncode == 0:
                return True
        except Exception:
            pass

    return False

def discover_benchmarks(filter_names=None):
    if not BENCHMARKS_DIR.exists():
        print(f"[ERROR] Benchmarks directory not found: {BENCHMARKS_DIR}")
        sys.exit(1)

    benchmarks = sorted(b for b in BENCHMARKS_DIR.glob("*.js") if b.name != "empty.js")
    if filter_names:
        filter_set = set(filter_names)
        benchmarks = [b for b in benchmarks if b.stem in filter_set or b.name in filter_set]

    return benchmarks

def engine_command(engine, script_path):
    template = [engine["command"]] + engine.get("args", ["{file}"])
    return [str(script_path.resolve()) if arg == "{file}" else arg for arg in template]

def measure_startup(engine, iterations, warmup):
    """Empty-script whole-process wall time, including shutdown and parent overhead."""
    command = engine_command(engine, BENCHMARKS_DIR / "empty.js")

    def once():
        start = time.perf_counter()
        error = None
        try:
            proc = subprocess.run(command, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                  text=True, timeout=30, cwd=str(BASE_DIR))
            if proc.returncode != 0:
                error = proc.stderr.strip() or f"Exited with code {proc.returncode}"
        except subprocess.TimeoutExpired:
            error = "Timeout after 30s"
        except Exception as exc:
            error = str(exc)
        return {"wall_duration_ms": (time.perf_counter() - start) * 1000,
                "success": error is None, "error": error}

    warmups = [once() for _ in range(warmup)]
    measurements = [once() for _ in range(iterations)]
    samples = [result["wall_duration_ms"] for result in measurements if result["success"]]
    errors = [result["error"] for result in measurements if not result["success"]]
    return {"samples": samples, "stats": calculate_stats(samples),
            "measurements": measurements, "warmup_results": warmups,
            "successful_iterations": len(samples), "failed_iterations": len(errors),
            "error": "; ".join(errors) if errors else None}

def run_single_benchmark(engine, script_path):
    resolved_cmd = engine_command(engine, script_path)

    start_wall = time.perf_counter()
    try:
        proc = subprocess.run(
            resolved_cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            timeout=30,
            cwd=str(BASE_DIR)
        )
        end_wall = time.perf_counter()
        wall_duration_ms = (end_wall - start_wall) * 1000.0

        if proc.returncode != 0:
            return {
                "success": False,
                "error": proc.stderr.strip() or f"Exited with code {proc.returncode}",
                "duration_ms": wall_duration_ms,
                "checksum": None
            }

        # Parse BENCHMARK_OUTPUT line
        for line in proc.stdout.splitlines():
            if line.startswith(PREFIX):
                json_part = line[len(PREFIX):].strip()
                try:
                    payload = json.loads(json_part)
                    if not isinstance(payload, dict):
                        continue
                    duration = payload.get("duration_ms")
                    if (type(duration) not in (int, float)
                            or not math.isfinite(duration) or duration < 0
                            or type(payload.get("checksum")) not in (int, float)
                            or not math.isfinite(payload["checksum"])):
                        continue
                    return {
                        "success": True,
                        "duration_ms": float(duration),
                        "wall_duration_ms": wall_duration_ms,
                        "checksum": payload.get("checksum"),
                        "clock": payload.get("clock", "unknown"),
                        "category": payload.get("category", "General"),
                        "error": None
                    }
                except (ValueError, TypeError, OverflowError):
                    continue

        return {
            "success": False,
            "duration_ms": wall_duration_ms,
            "wall_duration_ms": wall_duration_ms,
            "checksum": None,
            "error": "Missing or invalid BENCHMARK_OUTPUT (finite nonnegative duration_ms and finite numeric checksum required)"
        }

    except subprocess.TimeoutExpired:
        return {
            "success": False,
            "error": "Timeout after 30s",
            "duration_ms": 30000.0,
            "checksum": None
        }
    except Exception as exc:
        return {
            "success": False,
            "error": str(exc),
            "duration_ms": 0.0,
            "checksum": None
        }

def load_expected_checksums():
    """Frozen Node-generated answers, independent of engines in the current run."""
    path = BENCHMARKS_DIR / "expected.json"
    with open(path, "r", encoding="utf-8") as f:
        entries = json.load(f)["benchmarks"]
    expected = {}
    for name, entry in entries.items():
        value = entry["checksum"]
        if type(value) not in (int, float) or not math.isfinite(value):
            raise ValueError(f"Invalid expected checksum for {name}")
        expected[name] = value
    return expected

def validated_comparison(data, baseline, is_baseline=False):
    """One ratio/parity policy for terminal, Markdown and every HTML baseline."""
    result = {"speedup": None, "label": "n/a (unavailable)"}
    if not data or data.get("error"):
        result["label"] = "n/a (measurement failed)"
    elif data.get("checksum_status") != "PASS":
        result["label"] = data.get("checksum_status", "UNVERIFIED")
    elif not baseline or baseline.get("error"):
        result["label"] = "n/a (baseline unavailable)"
    elif baseline.get("checksum_status") != "PASS":
        result["label"] = "n/a (baseline invalid)"
    else:
        mean, base_mean = data.get("mean"), baseline.get("mean")
        if any(type(value) not in (int, float) or not math.isfinite(value)
               for value in (mean, base_mean)):
            return result
        if mean <= 0 or base_mean <= 0:
            result["label"] = "n/a (below timer resolution)"
        else:
            speedup = base_mean / mean
            result["speedup"] = speedup
            result["label"] = ("1.00x (Base)" if is_baseline else
                               f"{speedup:.2f}x faster" if speedup >= 1 else
                               f"{1 / speedup:.2f}x slower")
    return result

def checksum_status(checksums, expected, iterations, failed=False):
    if failed:
        return "FAIL"
    if expected is None:
        return "UNVERIFIED"
    if (len(checksums) == iterations
            and all(type(value) in (int, float) and value == expected for value in checksums)):
        return "PASS"
    return "MISMATCH"

def calculate_stats(samples):
    if not samples:
        return {"mean": 0.0, "median": 0.0, "std_dev": 0.0, "min": 0.0, "max": 0.0}
    mean = statistics.mean(samples)
    median = statistics.median(samples)
    std_dev = statistics.stdev(samples) if len(samples) > 1 else 0.0
    return {
        "mean": mean,
        "median": median,
        "std_dev": std_dev,
        "min": min(samples),
        "max": max(samples)
    }

def print_header(title):
    print("\n" + "=" * 80)
    print(f"  {title}")
    print("=" * 80)

def main():
    parser = argparse.ArgumentParser(description="Multi-Engine JavaScript Benchmark Runner")
    parser.add_argument("--engines", nargs="+", help="Filter engines by ID (e.g. r8 v8_turbofan bun)")
    parser.add_argument("--type", choices=["all", "engines", "runtimes", "engine", "runtime"], default="all",
                        help="Filter execution target: 'engines' (pure VMs: R8, d8, QuickJS, JSC) or 'runtimes' (Bun, Node, Deno), or 'all' (default)")
    parser.add_argument("--benchmarks", nargs="+", help="Filter benchmarks by name (e.g. 01_arithmetic_loop)")
    parser.add_argument("--iterations", type=int, default=5, help="Number of measurement runs (default: 5)")
    parser.add_argument("--warmup", type=int, default=2, help="Number of warmup runs (default: 2)")
    parser.add_argument("--auto-install", action="store_true", help="Automatically install missing engines/runtimes into local .engines/ directory")
    parser.add_argument("--install", nargs="*", default=None, help="Explicitly install specified engines (e.g. --install bun r8 or --install all) and exit")
    parser.add_argument("--sync-upstream", action="store_true", help="Synchronize benchmarks from official origin repositories (skips existing files unless --force is passed)")
    parser.add_argument("--force", action="store_true", help="Force re-download / overwrite existing cached scripts or engines")
    parser.add_argument("--baseline", type=str, default="v8_turbofan",
                        help="Baseline engine ID for relative speedup calculations (default: v8_turbofan)")
    parser.add_argument("--no-html", action="store_true", help="Skip generating HTML report")
    parser.add_argument("--output-dir", type=str, default=str(RESULTS_DIR), help="Output directory for reports")
    args = parser.parse_args()
    if args.iterations < 1 or args.warmup < 0:
        parser.error("--iterations must be positive and --warmup must be nonnegative")

    # Handle --sync-upstream action
    if args.sync_upstream:
        from fetch_upstream import sync_upstream_benchmarks
        ok = sync_upstream_benchmarks(force=args.force)
        if not ok:
            sys.exit(1)
        # Exit early if invoked specifically as a sync maintenance task
        if not args.engines and not args.benchmarks and not args.auto_install and args.install is None and "--iterations" not in sys.argv and "--warmup" not in sys.argv:
            print("\n[OK] Upstream benchmark synchronization routine complete.")
            sys.exit(0)

    # Handle explicit --install action
    if args.install is not None:
        print_header("JavaScript Engine Installer")
        all_engines = load_engine_registry()
        targets = []
        if len(args.install) == 0 or "all" in args.install:
            targets = [e for e in all_engines if "install" in e]
        else:
            for tid in args.install:
                found_eng = next((e for e in all_engines if e["id"] == tid), None)
                if found_eng:
                    targets.append(found_eng)
                else:
                    print(f"[-] Unknown engine ID for installation: {tid}")

        if not targets:
            print("[!] No matching installable engines found.")
            sys.exit(1)

        print(f"Installing {len(targets)} target(s)...")
        for e in targets:
            install_engine(e, force=args.force if args.force else True)
        print("\n[OK] Installation routine complete.")
        sys.exit(0)

    out_dir = Path(args.output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    print_header("JavaScript Engines Benchmark Runner")
    print(f"Directory:    {BASE_DIR}")
    print(f"Filter Type:  {args.type}")
    print(f"Iterations:   {args.iterations} measurement runs, {args.warmup} warmups")
    if args.auto_install:
        print(f"Auto-install: Enabled (targets installed to {BASE_DIR / '.engines'})")

    # 1. Discover Engines
    all_engines = load_engine_registry()
    active_engines = []

    target_type = None
    if args.type in ("engines", "engine"):
        target_type = "engine"
    elif args.type in ("runtimes", "runtime"):
        target_type = "runtime"

    for eng in all_engines:
        eng_id = eng["id"]
        if target_type and eng.get("type") != target_type:
            continue

        if args.engines and eng_id not in args.engines:
            continue

        enabled = eng.get("enabled", "auto")
        if enabled is True:
            active_engines.append(eng)
        elif enabled == "auto":
            if check_engine_availability(eng, auto_install=args.auto_install):
                active_engines.append(eng)
            else:
                if eng_id == "javascriptcore":
                    print(f"[-] Engine '{eng['name']}' ({eng_id}) not found (Apple ships no standalone Windows/Linux binaries; WebKit JSC is evaluated via Bun). Skipping.")
                else:
                    print(f"[-] Engine '{eng['name']}' ({eng_id}) not found on system. Skipping.")
        else:
            print(f"[-] Engine '{eng['name']}' ({eng_id}) disabled in engines.json.")

    if not active_engines:
        print("\n[ERROR] No active JavaScript engines available to benchmark matching the criteria!")
        sys.exit(1)

    print(f"\n[+] Active Engines ({len(active_engines)}):")
    for eng in active_engines:
        e_type = eng.get("type", "engine").upper()
        e_backend = eng.get("engine_backend", "VM")
        print(f"    * {eng['name']:<30} [{e_type}: {e_backend:<22}] [{eng['id']}] -> {eng['command']}")

    # 2. Discover Benchmarks
    benchmark_files = discover_benchmarks(args.benchmarks)
    if not benchmark_files:
        print("\n[ERROR] No benchmark scripts found!")
        sys.exit(1)

    print(f"\n[+] Benchmarks ({len(benchmark_files)}):")
    for b in benchmark_files:
        print(f"    * {b.stem}")

    print_header("Empty-script whole-process wall time (never subtracted)")
    startup_results = {}
    for eng in active_engines:
        startup = measure_startup(eng, args.iterations, args.warmup)
        startup_results[eng["id"]] = startup
        stats = startup["stats"]
        label = (f"{stats['mean']:.2f} ms (±{stats['std_dev']:.2f})"
                 if not startup["error"] else f"ERR: {startup['error']}")
        print(f"  {eng['name']}: {label}")

    # 3. Execution Phase
    sources_manifest_path = BENCHMARKS_DIR / "sources.json"
    sources_map = {}
    if sources_manifest_path.exists():
        try:
            with open(sources_manifest_path, "r", encoding="utf-8") as f:
                sources_data = json.load(f)
                for item in sources_data:
                    sources_map[item["id"]] = item
        except Exception:
            pass

    expected_checksums = load_expected_checksums()
    bench_meta_list = []
    results = {}

    for b_file in benchmark_files:
        b_id = b_file.stem
        print_header(f"Running Benchmark: {b_id}")
        results[b_id] = {}
        category = "General"

        for eng in active_engines:
            eng_id = eng["id"]
            sys.stdout.write(f"  [{eng['name']:<28}] Warming up ({args.warmup})... ")
            sys.stdout.flush()

            # Warmup runs
            warmup_results = [run_single_benchmark(eng, b_file) for _ in range(args.warmup)]

            sys.stdout.write(f"Measuring ({args.iterations})... ")
            sys.stdout.flush()

            durations = []
            wall_durations = []
            checksum = None
            checksums = []
            measurements = []
            last_err = None

            for _ in range(args.iterations):
                res = run_single_benchmark(eng, b_file)
                measurements.append(res)
                checksums.append(res.get("checksum"))
                if res["success"]:
                    durations.append(res["duration_ms"])
                    wall_durations.append(res["wall_duration_ms"])
                    checksum = res["checksum"]
                    if res.get("category"):
                        category = res["category"]
                else:
                    last_err = res["error"]

            if durations:
                stats = calculate_stats(durations)
                results[b_id][eng_id] = {
                    "mean": stats["mean"],
                    "median": stats["median"],
                    "std_dev": stats["std_dev"],
                    "min": stats["min"],
                    "max": stats["max"],
                    "checksum": checksum,
                    "samples": durations,
                    "wall_samples": wall_durations,
                    "wall_stats": calculate_stats(wall_durations),
                    "error": last_err
                }
                print(f"Done: {stats['mean']:6.2f} ms (±{stats['std_dev']:4.2f}) [Checksum: {checksum}]")
            else:
                results[b_id][eng_id] = {
                    "mean": 0.0,
                    "median": 0.0,
                    "std_dev": 0.0,
                    "min": 0.0,
                    "max": 0.0,
                    "checksum": None,
                    "samples": [],
                    "error": last_err
                }
                print(f"FAILED! ({last_err})")

            data = results[b_id][eng_id]
            clocks = sorted({res.get("clock", "unknown") for res in measurements if res["success"]})
            data["clocks"] = clocks
            data["clock"] = clocks[0] if len(clocks) == 1 else ("mixed" if clocks else "unknown")
            eng["clocks"] = sorted(set(eng.get("clocks", [])) | set(clocks))
            data["checksums"] = checksums
            data["expected_checksum"] = expected_checksums.get(b_id)
            data["measurements"] = measurements
            data["warmup_results"] = warmup_results
            data["successful_iterations"] = len(durations)
            data["failed_iterations"] = args.iterations - len(durations)
            data["checksum_status"] = checksum_status(
                checksums, data["expected_checksum"], args.iterations, bool(last_err))

        source_item = sources_map.get(b_id, {})
        author = source_item.get("author", "Standard Benchmark")
        bench_meta_list.append({
            "id": b_id,
            "name": b_id,
            "category": category,
            "author": author
        })

    # 4. Checksum Parity Validation & Results Summary Table
    print_header("Performance Summary & Checksum Validation")

    # Determine baseline engine (from --baseline or default v8_turbofan or first available)
    avail_engine_ids = [e["id"] for e in active_engines]
    baseline_id = args.baseline
    if baseline_id not in avail_engine_ids:
        if "v8_turbofan" in avail_engine_ids:
            baseline_id = "v8_turbofan"
        elif avail_engine_ids:
            baseline_id = avail_engine_ids[0]
        else:
            baseline_id = "v8_turbofan"

    # Calculate dynamic column widths based on longest workload and engine name
    bench_col_w = max(len("Benchmark"), max((len(b["id"]) for b in bench_meta_list), default=20))
    target_col_w = max(len("Target"), max((len(eng["name"]) for eng in active_engines), default=24))
    type_col_w = 8
    mean_col_w = 10
    median_col_w = 10
    stddev_col_w = 9
    baseline_col_w = 15
    checksum_col_w = 12

    header_fmt = (
        f"{{:<{bench_col_w}}} | "
        f"{{:<{target_col_w}}} | "
        f"{{:<{type_col_w}}} | "
        f"{{:>{mean_col_w}}} | "
        f"{{:>{median_col_w}}} | "
        f"{{:>{stddev_col_w}}} | "
        f"{{:>{baseline_col_w}}} | "
        f"{{:<{checksum_col_w}}}"
    )
    separator_len = (
        bench_col_w + target_col_w + type_col_w +
        mean_col_w + median_col_w + stddev_col_w +
        baseline_col_w + checksum_col_w + (7 * 3)
    )
    print(header_fmt.format("Benchmark", "Target", "Type", "Mean (ms)", "Median", "StdDev", "vs Baseline", "Checksum"))
    print("-" * separator_len)

    summary_md_rows = []

    for b_meta in bench_meta_list:
        b_id = b_meta["id"]
        b_res = results[b_id]
        # Export comparisons for every selectable HTML baseline.
        for e_id, data in b_res.items():
            data["comparisons"] = {
                candidate_id: validated_comparison(
                    data, b_res.get(candidate_id), e_id == candidate_id)
                for candidate_id in avail_engine_ids
            }

        for eng in active_engines:
            e_id = eng["id"]
            e_type = eng.get("type", "engine").capitalize()
            e_backend = eng.get("engine_backend", "VM")
            data = b_res.get(e_id, {})
            if data.get("error"):
                print(header_fmt.format(b_id, eng["name"], e_type, "ERR", "ERR", "ERR", "N/A", "FAIL"))
                summary_md_rows.append(f"| `{b_id}` | {b_meta.get('author', 'Standard')} | {eng['name']} | **{e_type}** | {e_backend} | ERR | ERR | - | FAIL |")
                continue

            mean = data["mean"]
            median = data["median"]
            std_dev = data["std_dev"]
            csum = data["checksum"]

            csum_status = data["checksum_status"]

            rel_str = data["comparisons"][baseline_id]["label"]

            print(header_fmt.format(b_id, eng["name"], e_type, f"{mean:.2f}", f"{median:.2f}", f"±{std_dev:.2f}", rel_str, csum_status))
            summary_md_rows.append(f"| `{b_id}` | {b_meta.get('author', 'Standard')} | {eng['name']} | **{e_type}** | {e_backend} | {mean:.2f} ms | {median:.2f} ms | {rel_str} | `{csum}` ({csum_status}) |")

    # 5. Export JSON
    export_payload = {
        "timestamp": time.time() * 1000,
        "config": {
            "iterations": args.iterations,
            "warmup": args.warmup,
            "baseline": baseline_id,
            "timing": "in-script; whole-process wall_samples/wall_stats reported separately; startup not subtracted"
        },
        "engines": active_engines,
        "startup": startup_results,
        "benchmarks": bench_meta_list,
        "results": results
    }

    json_path = out_dir / "latest.json"
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(export_payload, f, indent=2)
    print(f"\n[+] Raw results written to: {json_path}")

    # 6. Export Summary Markdown
    baseline_eng = next((e for e in active_engines if e["id"] == baseline_id), None)
    baseline_label = baseline_eng["name"] if baseline_eng else baseline_id
    summary_md_path = out_dir / "summary.md"
    with open(summary_md_path, "w", encoding="utf-8") as f:
        f.write("# JavaScript Engines Benchmark Summary\n\n")
        f.write(f"Generated on {time.ctime()} with {args.iterations} measurement passes and {args.warmup} warmups.\n\n")
        f.write("Durations use in-script timers. JSON wall_samples/wall_stats include process startup, parsing, in-script warmup, output and shutdown; empty-script startup/exit wall time is measured separately below and never subtracted.\n\n")
        f.write("## Empty-script whole-process wall time\n\n")
        f.write("Includes launch, empty-file evaluation, shutdown and parent overhead. Same engine flags; separate fresh-process warmups and samples.\n\n")
        f.write("| Engine | Mean (ms) | Median (ms) | Stddev (ms) | Successful / requested |\n")
        f.write("|:---|---:|---:|---:|:---:|\n")
        for eng in active_engines:
            startup = startup_results[eng["id"]]
            stats = startup["stats"]
            values = ("ERR | ERR | ERR" if startup["error"]
                      else f"{stats['mean']:.2f} | {stats['median']:.2f} | {stats['std_dev']:.2f}")
            f.write(f"| {eng['name']} | {values} | {startup['successful_iterations']} / {args.iterations} |\n")
        f.write("\n## In-script workloads\n\n")
        f.write(f"| Benchmark | Author / Origin | Target | Type | VM Backend | Mean Duration | Median Duration | vs Baseline ({baseline_label}) | Mathematical Checksum |\n")
        f.write("|:---|:---|:---|:---:|:---|:---:|:---:|:---:|:---:|\n")
        for row in summary_md_rows:
            f.write(row + "\n")
    print(f"[+] Summary markdown written to: {summary_md_path}")

    # 7. Generate Interactive HTML Report
    if not args.no_html:
        html_template_path = TEMPLATES_DIR / "report_template.html"
        if html_template_path.exists():
            with open(html_template_path, "r", encoding="utf-8") as f:
                template_str = f.read()

            rendered_html = template_str.replace(
                "/*BENCHMARK_DATA_PLACEHOLDER*/",
                json.dumps(export_payload)
            )

            html_out_path = out_dir / "report.html"
            with open(html_out_path, "w", encoding="utf-8") as f:
                f.write(rendered_html)

            print(f"[+] Interactive HTML report generated: {html_out_path}")
        else:
            print(f"[WARN] HTML template not found at {html_template_path}")

    passed = all(data["checksum_status"] == "PASS"
                 for b_res in results.values() for data in b_res.values())
    print("\n[SUCCESS] Benchmark run complete!" if passed
          else "\n[FAIL] Benchmark run contains failed or unverified checksums.")
    return 0 if passed else 1

if __name__ == "__main__":
    sys.exit(main())
