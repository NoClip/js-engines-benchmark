# Multi-Engine JavaScript Benchmark Suite

[![Python](https://img.shields.io/badge/Python-3.8%2B-blue.svg)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Zero Dependencies](https://img.shields.io/badge/Dependencies-Standard%20Library%20Only-brightgreen.svg)]()
[![Platform](https://img.shields.io/badge/Platform-Windows%20%7C%20Linux%20%7C%20macOS-lightgrey.svg)]()
[![Made With AI](https://img.shields.io/badge/Made%20With-AI-blueviolet.svg)](#)

A JavaScript kernel benchmark suite with frozen expected checksums, per-process measurements and separate startup reporting.

Built to compare **R8 (Rust V8)**, **Node's default V8 JIT and V8 jitless**, **Bun (JavaScriptCore)**, **Deno**, **QuickJS**, **SpiderMonkey**, and custom JavaScript engines with **zero code modifications**.

---

## 📑 Table of Contents

- ⚡ [Quickstart](#quickstart)
- 📖 [Complete Usage Guide](#complete-usage-guide)
  - [1. Basic Execution (All Engines & Benchmarks)](#1-basic-execution)
  - [2. Pure Engines vs. Runtimes Filtering (`--type`)](#2-pure-engines-vs-runtimes-filtering---type)
  - [3. Automated Zero-Permission Engine Installer (`--auto-install` & `--install`)](#3-automated-zero-permission-engine-installer---auto-install----install)
  - [4. Origin Upstream Benchmark Synchronization (`--sync-upstream`)](#4-origin-upstream-benchmark-synchronization---sync-upstream)
  - [5. Filtering Specific Engines](#5-filtering-specific-engines)
  - [6. Filtering Specific Benchmarks](#6-filtering-specific-benchmarks)
  - [7. Custom Warmup & Measurement Iterations](#7-custom-warmup--measurement-iterations)
  - [8. Headless / CI Mode & Custom Output Directory](#8-headless--ci-mode--custom-output-directory)
  - [9. Viewing Reports & Outputs](#9-viewing-reports--outputs)
  - [10. Complete CLI Reference Table](#10-complete-cli-reference-table)
- 🛠️ [Engine Installation Guide](#engine-installation-guide)
  - [1. R8 (Rust V8)](#1-r8-rust-v8)
  - [2. Google V8 (TurboFan & Jitless)](#2-google-v8-turbofan--jitless)
  - [3. Bun (JavaScriptCore)](#3-bun-javascriptcore)
  - [4. Deno (V8 Runtime)](#4-deno-v8-runtime)
  - [5. QuickJS](#5-quickjs)
  - [6. Universal Engine Installer (`jsvu`)](#6-universal-engine-installer-jsvu)
- 📊 [Included Benchmarks & Latest Results](#included-benchmarks--latest-results)
- 🙏 [Credits & Attribution](#credits--attribution)
- ➕ [Adding Custom Benchmarks](#adding-custom-benchmarks)
- ⚙️ [Adding New Engines (`engines.json`)](#adding-new-engines-enginesjson)
- 📄 [License](#license)

---

<a id="quickstart"></a>
## ⚡ Quickstart

### Prerequisites
- **Python 3.8+** (Zero external pip packages needed; uses Python standard library only).

```bash
# 1. Clone the benchmark suite
git clone https://github.com/NoClip/js-engines-benchmark.git
cd js-engines-benchmark

# 2. Run with zero-setup auto-install (provisions R8, Google d8, SpiderMonkey, Bun, Deno, QuickJS)
python runner.py --auto-install

# Or run with existing system-installed engines
python runner.py
```

> **Zero-Permission Portable Installs**: Running `--auto-install` downloads official portable prebuilt binaries locally into `.engines/`. No compilers, build tools, root, or administrator privileges are ever required!

---

<a id="complete-usage-guide"></a>
## 📖 Complete Usage Guide

### 1. Basic Execution
Run all 12 benchmarks across all detected JavaScript engines and runtimes on your system with default settings (2 warmups, 5 iterations):
```bash
python runner.py
```

### 2. Pure Engines vs. Runtimes Filtering (`--type`)
Distinguish between pure JavaScript Virtual Machines and full application runtimes:
```bash
# Benchmark ONLY pure JavaScript Engines (R8, Google V8 d8, Mozilla SpiderMonkey sm, QuickJS, Apple JSC)
python runner.py --type engines

# Benchmark ONLY JavaScript Runtimes (Bun, Node.js, Deno)
python runner.py --type runtimes

# Benchmark both engines and runtimes (Default)
python runner.py --type all
```

> **Taxonomy Note**:
> - **JS Engine (VM)**: Pure execution engine that compiles and runs JavaScript bytecode/machine code without I/O runtimes (e.g. **R8 (Rust V8)**, **Google V8 Standalone (`d8`)**, **Mozilla SpiderMonkey (`sm`)**, **QuickJS (`qjs`)**, **JavaScriptCore (`jsc`)**).
> - **JS Runtime**: Application environment bundling a JS engine with event loop, OS I/O, and Web APIs (e.g. **Bun** = WebKit JSC + Zig, **Node.js** = Google V8 + libuv, **Deno** = Google V8 + Tokio).

### 3. Automated Zero-Permission Engine Installer (`--auto-install` & `--install`)
Never worry about manually downloading or configuring engines. The built-in provisioner downloads official prebuilt binaries locally into a portable `.engines/` directory with zero root/admin requirements:
```bash
# Automatically install any missing engines/runtimes before benchmarking
python runner.py --auto-install

# Pre-install specific engines on demand
python runner.py --install r8 v8_standalone spidermonkey bun deno quickjs

# Pre-install all supported engines in one command
python runner.py --install all
```

### 4. Origin Upstream Benchmark Synchronization (`--sync-upstream`)
Synchronize benchmarks directly with their official origin repositories (Bun's `oven-sh/bun/bench/`, Google V8, CLBG, Kraken, SunSpider).

The synchronizer performs **smart cache checking**: it verifies whether each benchmark script already exists locally in `benchmarks/` and **will not re-download** files that are already cached:
```bash
# Check and synchronize benchmarks from origin repositories (skips already downloaded scripts)
python runner.py --sync-upstream

# Force re-download and re-verification of all origin benchmark scripts
python runner.py --sync-upstream --force

# Or run the dedicated synchronizer script directly:
python fetch_upstream.py
```

### 5. Filtering Specific Engines
Use `--engines` to specify one or more engine IDs defined in `engines.json`:
```bash
# Compare R8 against Google V8 TurboFan
python runner.py --engines r8 v8_turbofan

# Compare R8 against both Google V8 TurboFan and Google V8 Jitless
python runner.py --engines r8 v8_turbofan v8_jitless

# Compare all available engines including Bun and Deno
python runner.py --engines r8 v8_turbofan bun deno quickjs
```

### 6. Filtering Specific Benchmarks
Use `--benchmarks` to specify one or more benchmark script names (stem or full filename):
```bash
# Run only recursive fibonacci
python runner.py --benchmarks 02_recursive_fibonacci

# Run arithmetic loop and prime sieve
python runner.py --benchmarks 01_arithmetic_loop 08_prime_sieve
```

### 7. Custom Warmup & Measurement Iterations
Set the number of fresh-process conditioning runs and measured processes using `--warmup` and `--iterations`:
```bash
# Quick test (0 warmups, 1 measurement run)
python runner.py --warmup 0 --iterations 1

# More samples (5 fresh-process conditioning runs, 20 measurements)
python runner.py --warmup 5 --iterations 20
```

Outer warmups and measured iterations each launch a fresh process. Outer warmups can condition filesystem/OS caches; they do not preserve JIT state. Each script also makes its own small untimed in-process warmup call, which does not guarantee steady-state JIT tiering.

Reported workload times come from the script's `performance.now` or `Date.now` clock, after its inner warmup. Parsing/startup, logging and shutdown are outside that interval. JSON keeps whole-process `wall_samples`/`wall_stats` separately and records the clock per result/engine. A separate empty-script section measures launch, empty-file evaluation and shutdown using the same flags, warmup count and measurement count. Startup is never subtracted.

Mean/median and sample standard deviation describe successful timing samples; every measurement outcome and checksum is retained. PASS requires every requested measured iteration to succeed and match the frozen value in [benchmarks/expected.json](benchmarks/expected.json), including the baseline engine. Failures, missing expected values and mismatches produce a nonzero runner exit status. Warmup outcomes are retained separately and are not part of measured PASS. Expected values were generated once with installed Node and stored independently of engines in later comparisons; they are regression answers, not independent proofs of algorithm correctness.

Ratios require verified target and baseline results with positive finite means; zero/missing/invalid data has no ratio. CLI, Markdown and HTML use the same exported comparisons, including when the HTML baseline changes. A few-ms result still needs caution, especially with Date.now's integer milliseconds. Default Node (`v8_turbofan`) does not force the TurboFan tier; `v8_jitless` explicitly passes `--jitless`.

### 8. Headless / CI Mode & Custom Output Directory
For automated testing in CI/CD pipelines:
```bash
# Skip HTML report generation and output results to custom folder
python runner.py --no-html --output-dir ./ci-artifacts
```

### 9. Viewing Reports & Outputs
After running the benchmark suite, the tool generates multiple report formats:

1. **Terminal Summary Table**: Real-time mean execution time, target type (Engine vs Runtime), VM backend, standard deviation ($\pm\sigma$), speedup vs baseline, and expected-checksum validation status.
2. **Interactive HTML5 Dashboard (`results/report.html`, or your output directory)**:
   - Open in your browser:
     - **Windows**: `start results/report.html`
     - **macOS**: `open results/report.html`
     - **Linux**: `xdg-open results/report.html`
   - Features dynamic Bar Charts, Speedup Multipliers, Engine vs. Runtime Badges, and Category Breakdowns powered by Chart.js.
3. **Machine-Readable JSON (`results/latest.json`)**: Full execution metadata, engine type, engine backend, raw timing samples, median, min, max, stddev, every checksum/outcome, expected answers, per-engine clocks, startup samples and validated comparisons for automated analysis.
4. **Markdown Table (`results/summary.md`)**: GitHub-flavored markdown table with target type badges ready for copy-pasting into pull requests or READMEs.

### 10. Complete CLI Reference Table

| Argument | Flag | Type | Default | Description |
|:---|:---|:---:|:---:|:---|
| Target Type | `--type` | `str` | `all` | Filter execution target: `engines` (pure VMs: R8, d8, QuickJS, JSC), `runtimes` (Bun, Node, Deno), or `all`. |
| Auto-Install | `--auto-install` | `flag` | `False` | Automatically download and provision missing engines into local `.engines/`. |
| Manual Install | `--install` | `str...` | `None` | Pre-install specified engines (e.g. `--install bun r8 quickjs` or `--install all`) and exit. |
| Upstream Sync | `--sync-upstream` | `flag` | `False` | Synchronize benchmarks from origin repositories (Bun, V8, CLBG). Skips existing files unless `--force` is used. |
| Force Overwrite | `--force` | `flag` | `False` | Forces re-download and re-verification of cached scripts or prebuilt engine binaries. |
| Filter Engines | `--engines` | `str...` | *All detected* | Space-separated engine IDs to benchmark (`r8`, `v8_turbofan`, `v8_jitless`, `bun`, `deno`, `quickjs`). |
| Filter Benchmarks | `--benchmarks` | `str...` | *All (01-12)* | Space-separated benchmark names (e.g. `01_arithmetic_loop 02_recursive_fibonacci`). |
| Measurement Iterations | `--iterations` | `int` | `5` | Number of timed measurement runs per benchmark per engine. |
| Warmup Passes | `--warmup` | `int` | `2` | Fresh-process conditioning runs before measurements; may prime OS caches but do not retain JIT state. |
| Baseline Engine | `--baseline` | `str` | `v8_turbofan` | Baseline engine ID for relative speedup calculations (e.g. `bun`, `r8`, `v8_turbofan`). |
| Skip HTML Generation | `--no-html` | `flag` | `False` | Disables rendering the interactive `report.html` dashboard. |
| Output Directory | `--output-dir` | `str` | `results` | Path to directory where JSON, Markdown, and HTML reports are written. |
| Help | `-h`, `--help` | `flag` | - | Displays usage syntax, available flags, and exits. |

---

<a id="engine-installation-guide"></a>
## 🛠️ Engine Installation Guide

The benchmark runner auto-detects whichever engines are installed on your machine. Follow the instructions below for any engines you wish to include in your benchmark runs:

---

### 1. R8 (Rust V8)
[R8](https://github.com/NoClip/r8) is a high-performance JavaScript & WebAssembly engine based on Google V8 version 12.8.

#### Prebuilt Installation:
R8 is automatically downloaded and provisioned as an official prebuilt binary directly from [GitHub Releases](https://github.com/NoClip/r8/releases):

```bash
# Automatically provision R8 (and all missing engines) as prebuilt binaries
python runner.py --auto-install

# Or explicitly pre-install R8 prebuilt binary
python runner.py --install r8
```

- **Prebuilt Location**: Downloaded into `.engines/r8/r8.exe` (Windows) or `.engines/r8/r8` (Linux/macOS).
- **Zero Toolchains Required**: No Rust, Cargo, C++, or build tools needed.
- **Manual Override**: You can also point to any existing `r8` executable via environment variable `R8_PATH` (e.g. `export R8_PATH=/path/to/r8`) or system `PATH`.

---

### 2. Google V8 (TurboFan & Jitless)
Google V8 can be benchmarked directly through Node.js (which embeds official Google V8) or as a standalone `d8` binary.

#### Via Node.js (Recommended):
- **Windows**:
  ```powershell
  winget install OpenJS.NodeJS
  # Or with Chocolatey:
  choco install nodejs
  ```
- **macOS**:
  ```bash
  brew install node
  ```
- **Linux (Ubuntu/Debian)**:
  ```bash
  sudo apt update && sudo apt install nodejs
  ```
*Node.js enables benchmarking both **Google V8 TurboFan** (full JIT) and **Google V8 Jitless** (`node --jitless`) out of the box.*

---

### 3. Bun (JavaScriptCore)
[Bun](https://bun.sh/) is a high-performance JavaScript runtime built on WebKit's JavaScriptCore (JSC) engine.

- **Windows**:
  ```powershell
  powershell -c "irm bun.sh/install.ps1 | iex"
  ```
- **macOS & Linux**:
  ```bash
  curl -fsSL https://bun.sh/install | bash
  ```

---

### 4. Deno (V8 Runtime)
[Deno](https://deno.land/) is a modern TypeScript/JavaScript runtime powered by Google V8 and Rust.

- **Windows**:
  ```powershell
  winget install DenoLand.Deno
  # Or PowerShell:
  irm https://deno.land/install.ps1 | iex
  ```
- **macOS**:
  ```bash
  brew install deno
  ```
- **Linux**:
  ```bash
  curl -fsSL https://deno.land/install.sh | sh
  ```

---

### 5. QuickJS
[QuickJS](https://bellard.org/quickjs/) is Fabrice Bellard's ultra-lightweight, embeddable C JavaScript engine.

- **Windows**:
  ```powershell
  # Via MSYS2:
  pacman -S mingw-w64-x86_64-quickjs
  # Or Scoop:
  scoop install quickjs
  ```
- **macOS**:
  ```bash
  brew install quickjs
  ```
- **Linux (Ubuntu/Debian)**:
  ```bash
  sudo apt update && sudo apt install quickjs
  # Or compile from source:
  git clone https://github.com/bellard/quickjs.git
  cd quickjs && make && sudo make install
  ```

---

### 6. Universal Engine Installer: `jsvu`
[`jsvu`](https://github.com/GoogleChromeLabs/jsvu) (JavaScript Virtual Machine Universal installer) is an official Google tool to install standalone CLI developer shells for all major JS engines:

```bash
# 1. Install jsvu globally
npm install -g jsvu

# 2. Run jsvu and select engines (v8, spidermonkey, javascriptcore, quickjs, hermes)
jsvu

# 3. Add ~/.jsvu/bin (or %USERPROFILE%\.jsvu\bin on Windows) to your PATH
```
Once installed, standalone engine binaries (`v8`, `jsc`, `sm`, `qjs`) can be benchmarked directly.

---

<a id="included-benchmarks--latest-results"></a>
## 📊 Included Benchmarks & Latest Results

These are local, self-contained synthetic kernels inspired by the credited projects. They are not the upstream benchmark suites. The 09–12 names describe the simulation's theme; no networking, database server, Express library, package download or filesystem resolution is exercised.

| ID | Benchmark | What is measured in the timed call |
|:---|:---|:---|
| 01 | `01_arithmetic_loop` | 5,000,000 XOR/multiply/modulo accumulator iterations. |
| 02 | `02_recursive_fibonacci` | Naive recursive fib(29), returning 514229. |
| 03 | `03_object_shape_transitions` | Allocate 500,000 globally retained objects, add sum, delete y, add z, then consume properties and deletion state. |
| 04 | `04_typedarray_throughput` | Allocate one 1,000,000-element Int32Array, fill and reduce every entry. |
| 05 | `05_array_dynamic_ops` | Push 500,000 numbers into one dynamic array and reduce all elements. |
| 06 | `06_string_slicing_concat` | 200,000 substring/concatenation iterations with truncation; rolling hash consumes discarded and final characters. |
| 07 | `07_crypto_hash` | 500,000 custom six-round integer/bitwise hash calls. Despite the filename, this is neither cryptography nor standard FNV-1a. |
| 08 | `08_prime_sieve` | Uint8Array sieve through 1,000,000; sum every surviving prime modulo MOD. |
| 09 | `09_websocket_broadcast` | 1,500 synthetic unmask/broadcast loops, 32 in-memory client arrays, all 128 payload bytes consumed per client; integer rolling hash. |
| 10 | `10_postgres_row_decode` | Build one 100-row synthetic buffer and decode four fixed-offset fields for 2,000 repeated queries (200,000 row visits). Protocol metadata is not validated. |
| 11 | `11_express_pipeline` | 5,000 parses of a fixed HTTP request, header/auth handling and route-like branching; serialize and hash response headers and full body. |
| 12 | `12_package_resolver` | 600 traversals of a fixed 17-package in-memory graph, latest-version selection by SemVer 2.0.0 precedence, DFS ordering, and complete name/version hashing. No version-range solving. |

### Results and validation

[docs/ACCURACY_AUDIT.md](docs/ACCURACY_AUDIT.md) records the audit, fixed items and validation evidence. Generate local JSON, Markdown and HTML reports for the exact binaries under comparison. The previous example timings/checksums described different workloads and have been removed; they should not be used to rank the updated suite. Changed checksums and added observable work mean old and new timings are not directly comparable.

---

<a id="credits--attribution"></a>
## 🙏 Credits & Attribution

We gratefully acknowledge and credit the original authors, projects, and maintainers whose benchmark designs, algorithms, and engineering test suites are represented in this suite:

### 1. Bun Benchmark Suite (Workloads 09 – 12)
Special thanks and full credit to **Jarred Sumner** ([@Jarred-Sumner](https://github.com/Jarred-Sumner)) and the **Oven team** ([oven-sh](https://github.com/oven-sh)) for designing the outstanding real-world server workloads in the official [Bun Benchmark Suite](https://github.com/oven-sh/bun/tree/main/bench):
- **`09_websocket_broadcast`**: Adapted from Bun's WebSocket broadcast benchmark (`bench/websocket-server`), simulating RFC 6455 4-byte rotating XOR frame masking and multi-client dispatch.
- **`10_postgres_row_decode`**: Adapted from Bun's PostgreSQL benchmark (`bench/postgres`), simulating fixed-offset DataView big-endian field decoding from a synthetic row buffer.
- **`11_express_pipeline`**: Adapted from Bun's Express benchmark (`bench/express`), simulating fixed-string request parsing, auth/route-like branching, response serialization and hashing.
- **`12_package_resolver`**: Adapted from Bun's package manager install benchmark (`bench/install`), simulating fixed dependency-graph traversal, latest-version selection by semantic version precedence and topological sorting; no range solver.

*Bun is licensed under the MIT License. Copyright (c) Oven Authors and Jarred Sumner.*

### 2. Google V8 Engine Team & Chromium Authors (Workloads 01, 03, 04)
Credit to the **Google V8 Team** (Lars Bak, Kasper Lund, and V8 maintainers) for foundational JavaScript execution benchmarks:
- **`01_arithmetic_loop`**: Standard V8 Ignition / TurboFan JIT loop optimization and small integer (Smi) arithmetic throughput test (`test/benchmarks/cctest`).
- **`03_object_shape_transitions`**: Derived from V8's Hidden Class (Map) property transition and Inline Cache (IC) benchmark suite (`test/js-perf-test/Maps`).
- **`04_typedarray_throughput`**: High-throughput memory buffer allocation and contiguous numerical vector reduction from V8's TypedArray benchmarks (`test/js-perf-test/TypedArrays`).

### 3. The Computer Language Benchmarks Game & Classic Algorithms (Workloads 02, 08)
Credit to **The Computer Language Benchmarks Game (CLBG)** team and algorithmic pioneers:
- **`02_recursive_fibonacci`**: The canonical recursive function call and execution frame stack benchmark (`fib(29)`).
- **`08_prime_sieve`**: Classic Sieve of Eratosthenes memory-intensive prime sieve adapted to TypedArrays.

### 4. Apple WebKit & Mozilla Teams (Workloads 05, 06)
Credit to the **Apple WebKit** and **Mozilla JavaScript** teams for pioneering browser benchmarks:
- **`05_array_dynamic_ops`**: Dynamic buffer growth, continuous array reallocations, and element traversal derived from Mozilla Kraken and Google Octane.
- **`06_string_slicing_concat`**: String rope concatenation, slicing, and flattening adapted from the WebKit SunSpider Benchmark Suite.

### 5. Fowler–Noll–Vo Hashing Algorithm (Workload 07)
- **`07_crypto_hash`**: A local custom arithmetic/bitwise kernel inspired by non-cryptographic hashing. Its implementation is not FNV-1a; the FNV attribution supplies historical context, not algorithm equivalence.

---

### How We Adapted Upstream Benchmarks
Original upstream benchmarks often require live external servers, network sockets, `bun install`, or external HTTP stress testers (`oha`, `bombardier`). The scripts here are **self-contained, dependency-free synthetic ECMAScript workloads**. Engines execute identical sources and inputs. Frozen expected answers detect output differences; they do not make synthetic workloads equivalent to the original applications or establish reproducibility across machines and runs.

---

<a id="adding-custom-benchmarks"></a>
## ➕ Adding Custom Benchmarks

To add a new benchmark, place a `.js` file in the `benchmarks/` directory (e.g. `benchmarks/09_my_custom_workload.js`).

Each script must output a single line prefixed with `BENCHMARK_OUTPUT:` containing a JSON payload:

```javascript
// Cross-engine console/print and high-resolution timer
var log = typeof console !== "undefined" && console.log ? console.log : print;
var clock = typeof performance !== "undefined" && performance.now ? "performance.now" : "Date.now";
var now = clock === "performance.now" ? function() { return performance.now(); } : Date.now;

var start = now();

// --- Execute Your Workload Here ---
var checksum = 0;
for (var i = 0; i < 500000; i++) {
    checksum = (checksum + (i ^ 42)) | 0;
}

var end = now();
var duration = end - start; // Keep zero; do not invent a minimum duration.

// Print standardized JSON output
log("BENCHMARK_OUTPUT:" + JSON.stringify({
    name: "09_my_custom_workload",
    category: "Compute & JIT",
    duration_ms: duration,
    clock: clock,
    checksum: checksum
}));
```

The runner discovers the file on its next execution. Before expecting PASS, run it once with the installed Node, review the answer (and small independent correctness tests where practical), and add its frozen checksum and source SHA-256 under the benchmark stem in `benchmarks/expected.json`. The runner never replaces expected answers from the current baseline. An unlisted benchmark remains UNVERIFIED. Workload changes require an explicit expected-value update; preserve the Node version in the manifest provenance. `empty.js` is only a startup fixture and is excluded from benchmark discovery.

---

<a id="adding-new-engines-enginesjson"></a>
## ⚙️ Adding New Engines (`engines.json`)

To benchmark any other JavaScript runtime (e.g. SpiderMonkey, Hermes, or an experimental engine), simply add an entry to [`engines.json`](engines.json):

```json
{
  "id": "spidermonkey",
  "name": "Mozilla SpiderMonkey",
  "command": "sm",
  "args": ["-f", "{file}"],
  "enabled": "auto",
  "version_args": ["--version"],
  "description": "Mozilla Firefox SpiderMonkey JavaScript engine",
  "color": "#ff7139"
}
```

- `command`: Binary executable name (on `PATH`) or relative/absolute path.
- `args`: Command-line arguments. `{file}` is automatically substituted with the path to the benchmark script.
- `enabled`: `"auto"` (probes system for presence), `true` (always run), or `false` (disabled).
- `env` (optional): environment variables that may hold the binary path, e.g. `["SM_PATH"]`. `<ID>_PATH` and `<ID>_BIN` (e.g. `SPIDERMONKEY_PATH`) are always checked too.
- `paths` (optional): candidate binary locations, e.g. `["bin/js", "~/.jsvu/bin/spidermonkey"]`. `~`, `$VAR` and `%VAR%` are expanded, and relative paths are taken from the suite folder.

### How an engine binary is found (same on Windows, Linux and macOS)

1. An environment override (`env`, then `<ID>_PATH` / `<ID>_BIN`).
2. A copy installed in the local `.engines/<id>/` folder.
3. `--auto-install`, when the engine has `install` metadata.
4. `command`, when it is a path.
5. Each entry in `paths`.
6. The system `PATH`.
7. Running `command` with `version_args`.

You never write `.exe`: on Windows, `.exe`, `.cmd` and the other `PATHEXT` suffixes are tried automatically, so `bin/r8` finds `bin/r8.exe`. For example, to benchmark a local r8 build:

```bash
R8_PATH=../r8/target/release/r8 python3 runner.py --engines r8 v8_jitless
```

A sibling checkout at `../r8` with a release build is found without any variable.

---

<a id="license"></a>
## 📄 License

This project is open source and available under the [MIT License](LICENSE).
