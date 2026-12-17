# Benchmark accuracy audit

The current numbers support narrow comparisons of these JavaScript kernels. They do not establish general engine rankings, production service performance, or independently verified correctness.

The table preserves the original verdicts/evidence as historical findings. Its **Fixed** column describes the follow-up implementation; the validation section below supersedes the original measurement limits where results now exist.

Original scope: `runner.py`, `engines.json`, the 12 numbered benchmarks, and the report template where it affects interpretation, inspected at `a53180f`. No instruction/task files were found in the checked repository/ancestor locations. The first audit left benchmarks unchanged; the follow-up changes only the numbered benchmarks requested by the owner. No downloads, installs or pushes. The owner's `12_test.js` and `12_test2.js` were not opened or changed.

Initial environment checks on 2026-12-12: Darwin 27.2.0 arm64; Python 3.13.5; Node v26.15.0 / V8 14.6.202.34-node.58 at `/opt/homebrew/Cellar/node/26.15.0/bin/node`; NODE_OPTIONS absent from the version probe. R8 at `/path/to/r8/target/release/r8` reports `r8 12.8.0 (based on Google V8 12.8)`. SHA-256: R8 `f62d5cb9651f3c92db3af46a5cdbe54564c0f121a01bc6b429b06a3213c7d796`; Node `d43ee9b814f9cfa96b87fb42325cedeecd7f16d4e3883f823dcf3f4073241cc9`. The release-directory location identifies the selected binary, not its build options.

**Original measurement limit (before the follow-up):** the request to create the scratch harness stalled at filesystem approval and was interrupted before execution. At the owner's direction, engine timing experiments were not repeated. **NOT MEASURED** means no experimental result exists. Code inspection and deterministic mocked tests below are not engine timing evidence.

| Check | Verdict | Evidence | Fix | Fixed |
|:---|:---:|:---|:---|:---|
| 1. Timed interval | OK | Each numbered script takes start/end around one workload call, after a small in-process warmup and before JSON/logging. The runner normally uses that in-script duration. Startup, initial file parsing, warmup and exit are excluded; lazy compilation, JIT and GC occurring during the call can be included. | Label means as in-script workload times. This audit adds explicit JSON timing metadata and Markdown explanation. | Yes — explicit in-script labels; paired process wall samples retained. |
| 1. Whole-process time | PROBLEM | Originally perf_counter measured subprocess launch through I/O/exit but discarded wall time for valid output. Missing output silently changed to wall timing. Startup was neither separately measured/reported nor subtracted. | **Fixed:** successful results retain wall_duration_ms and export paired wall_samples/wall_stats separately. Wall minus script time is not a startup estimate: it also contains parsing, warmup, output, shutdown and parent overhead. | Yes — wall samples retained and startup has its own section. |
| 1. Startup relative to every benchmark | RISK | **NOT MEASURED:** empty-script mean/stddev for R8, default Node and Node --jitless; every benchmark mean for 01–12; all corresponding startup percentages. No harness results exist. | Later publish empty-script wall measurements using exact executable/flags as a separate metric. Do not subtract startup from already in-script timings. | Yes — measured once per engine in the full session; diagnostic ratios below. |
| 2. Clock and resolution | RISK | All scripts choose performance.now when present, otherwise Date.now. The intended first path is high-resolution/monotonic; Date.now is adjustable epoch time in integer ms. Actual availability/effective JS resolution per engine: **NOT MEASURED**. Executed Python clock metadata: mach_absolute_time(), monotonic=true, adjustable=false, nominal resolution 41.67 ns; this is not empirical accuracy. | Record selected JS clock and observed resolution. Python clock precision cannot improve script timing. | Partial — scripts/results/engine metadata identify the selected clock. Effective resolution remains NOT MEASURED. |
| 2. Short runs | RISK | A 1 ms tick is about 33% of a 3 ms duration, before JIT, scheduling and GC noise. Zero may mean below resolution. Empirical JS resolution and short-run variation here: **NOT MEASURED**. | Calibrate/repeat observable workloads to hundreds of milliseconds; report timer metadata and dispersion. Decimal formatting does not establish precision. | Open — workload sizes preserved as requested; no calibration or resolution experiment. |
| 2. Output/timing validation | PROBLEM | Executed mocked-subprocess probes of the original runner accepted ordinary stdout with no protocol, negative duration, NaN and infinity as success. These were protocol probes, not engine runs. | **Fixed:** require an object with numeric finite nonnegative duration_ms and non-null checksum; missing/malformed output fails instead of falling back to wall time. Zero duration/checksum remain accepted. | Yes — finite numeric protocol validation and deterministic boundary tests. |
| 3. Outer warmup | PROBLEM | Every warmup and measurement launches a fresh subprocess. Outer warmups may prime OS caches but cannot retain JIT state for measurements. README's claim that --warmup primes JIT compilation is misleading. | Describe as process/cache conditioning. Steady-state JIT testing requires warmup and measurements inside the same process, a larger methodology change. | Partial — README states fresh processes and no retained JIT state; process model preserved. |
| 3. Inner warmup | RISK | All 12 scripts have a separate small untimed call: 01 uses 100,000 versus 5,000,000 iterations; 02 uses fib(15) before fib(29); 12 uses 20 versus 600 resolutions. These can warm JIT state but do not prove convergence or TurboFan tiering. | Describe fixed warmups accurately; establish stable tiering before claiming steady-state throughput. | Documented — fixed inner warmups remain; steady-state tiering is not claimed. |
| 3. Statistics | OK | calculate_stats uses arithmetic mean, median, sample stddev (n−1), min/max. Executed [1,2,9] probe: mean 4, median 2, stddev 4.358898943540674, min 1/max 9. Singleton [4]: stddev 0. Tests also verify even-count median. | Keep formulas. ±stddev describes sample dispersion, not a confidence interval; singleton zero does not establish stability. | Unchanged — sample formulas verified; standard deviation is not a confidence interval. |
| 3. Outliers/failures/order | RISK | All successful timings enter the statistics; there is no trimming. Failed iterations disappear if any succeeds; only the last successful checksum survives. Warmup failures are ignored. Engine order is fixed/grouped, not alternated or randomized. | Retain every outcome/checksum and requested/success/failed counts; report instability and distributions. Alternate order and repeat sessions; avoid unexplained outlier deletion. | Partial — every measurement, checksum, failure and warmup retained. No trimming or randomized ordering. |
| 3. Iteration arguments | PROBLEM | Previously zero/negative iterations produced no measurements and negative warmups silently skipped warmup. | **Fixed:** reject iterations < 1 and warmup < 0 before writes; tested exit code 2. | Yes — invalid counts rejected before writes. |
| 4. PASS contract | PROBLEM | PASS compares the final checksum with a reference engine's final checksum, requiring non-null reference. There is no independent expected-value manifest. Baseline validates itself; earlier bad checksums can disappear. Nonempty output alone did not earn PASS, although it earned successful timing. | Independently establish expected results and validate every iteration, retaining all checksums. This needs a correctness contract beyond the small runner patch. | Yes — every requested measured checksum must match frozen expected.json, independently of the selected baseline. |
| 4. 01 arithmetic / 02 Fibonacci | OK | 01 accumulates each iteration's arithmetic modulo MOD; 02 returns the sum of both recursive branches. Printed answers depend on the computations. Cross-engine parity/actual optimizer behavior: **NOT MEASURED**. | Keep observable results and independent expected answers. Checksums cannot prohibit legal equivalent optimizations. | Frozen expected answers and every-iteration validation added. |
| 4. 03 object shapes | RISK | obj.sum enters the accumulator, but every object starts with the same x/y/sum properties. No deliberate shape addition/deletion occurs. Non-escaping allocations/property reads may legally become scalar arithmetic. | Rename or design real observable shape transitions/escaping objects before inferring allocation or transition speed. | Yes — 500,000 escaping objects; add sum, delete y, add z; consume all resulting properties and deletion state. |
| 4. 04 typed arrays / 05 arrays | OK | Every initialized typed-array entry in 04 and pushed element in 05 contributes to the sum. This observes total result, not necessarily allocation/store execution. | Preserve result dependencies; independently validate answers. Allocation-specific claims need additional evidence. | Frozen expected answers and every-iteration validation added. |
| 4. 06 strings | PROBLEM | Checksum observes only accumulated lengths, never characters. Same-length content changes preserve it; content work may be optimized away. | Consume/hash characters of produced strings and validate an independent answer. Benchmark unchanged here. | Yes — hash every discarded/final character; same-length mutation test. |
| 4. 07 hash / 08 sieve | OK | 07 sums every custom integer hash; 08 sums surviving primes, depending on sieve flags. The separate sieve count is unused. 07's multiplier 17/modulo algorithm is neither cryptographic nor standard FNV-1a. | Describe these as custom hash/sieve kernels, and validate expected results independently. | README clarifies custom non-cryptographic hash; frozen expected values added. |
| 4. 09 checksum coverage | PROBLEM | Unmask writes 128 bytes, but dispatch reads only positions 0,8,…,120. Other bytes do not influence the result. Client buffers do not escape; immediate store/read/checksum permits storage elimination. | Consume all produced bytes and make intended data movement observable. Current checksum does not guarantee full payload/broadcast work. | Yes — all 128 bytes consumed for each client; mutation test covers every byte. |
| 4. 10 checksum coverage | RISK | Four fixed-offset fields from every row influence the checksum; written protocol tags, lengths and field counts are never parsed/validated. | Limit claims to field decoding, or implement full frame validation with expected decoded results. | Scope documented — fixed-offset fields only; no full PostgreSQL protocol claim. |
| 4. 11 checksum coverage | PROBLEM | Only status, response-text length and index low bits enter the checksum. Same-length body corruption passes; CORS response headers are not serialized. | Observe content/relevant headers and check an expected response contract. | Yes — serialize headers and body; hash every character; header/body mutation tests. |
| 4. 12 checksum/semantics | PROBLEM | Checksum uses order/package-name lengths and positions, not name characters or selected versions. Equal-length substitutions may pass. Lexicographic version sort picks fixture version 4.21.9 over 4.21.10, unlike semver. | Hash full names/versions and validate a resolved graph/order; implement semantic version rules before making real resolver claims. | Yes — full names/versions hashed; SemVer 2.0.0 precedence including prereleases/build metadata tested. |
| 5. Flags/inputs/shims | OK | Registry: R8 [file], Node default [file], jitless Node [--jitless,file]. All receive the same absolute script and hardcoded inputs. No engine-name algorithm branches found; only console.log/print and performance.now/Date.now capability shims. | Preserve identical inputs; record resolved binaries, flags and inherited options. Timer capability differences still matter. | Preserved — same script/flags per engine; clocks are recorded. |
| 5. JIT/build identity | RISK | --jitless is explicitly configured; empirical jitless runtime-state check: **NOT MEASURED**. v8_turbofan is default Node, with no forced TurboFan tier. R8 release-directory binary/version verified; compiler/profile settings not verified. Identified V8 versions differ. | Compare exact binaries/configurations, not isolated Rust-versus-C++ or TurboFan-only effects. Record build revision/profile; inspect tiering separately if required. | Partial — README distinguishes default Node from forced TurboFan and records build limitations. |
| 6. Actual 09 workload | OK | Pure JS: synthetic payload/mask arrays, repeated XOR unmasking, every-eighth-byte updates to 32 in-memory “clients”, checksum over 1,500 broadcasts. No sockets, WebSocket API, real network or event-loop workload. | Call it a synthetic typed-array/XOR/loop kernel, not WebSocket throughput/latency. | README updated: pure JS, all payload bytes, no networking. |
| 6. Actual 10 workload | OK | Pure JS: build one 100-row DataView buffer inside the timed call, then read four fixed-offset fields per row for 2,000 “queries” (200,000 row visits). No PostgreSQL driver/server/SQL/network. | Call it synthetic DataView field decoding, not query performance. | README updated: synthetic fixed-offset DataView decoding. |
| 6. Actual 11 workload | OK | Pure JS: 5,000 parses of one fixed HTTP string, header lowercasing/auth presence, one route match, response-string construction and status/length checksum. Imports neither Express nor an HTTP server. | Call it synthetic string/object/branching work, not Express requests/sec. | README updated: string/object work with full response serialization/hash. |
| 6. Actual 12 workload | OK | Pure JS: 600 traversals of a small hardcoded registry, key enumeration, lexicographic version sorting, queue traversal, DFS ordering and length hashing. No filesystem, download, module loader, semver solver or installation. | Call it a fixed graph/object/sort kernel, not package-manager/module-resolution speed. | README updated: fixed graph and semantic version ordering; no range solver or I/O. |
| 7. Positive ratio math | OK | speedup = baseline_mean / target_mean. Baseline 2 ms versus target 4 ms means 2x slower; versus target 1 ms means 2x faster. Deterministic summary tests verify both directions and mismatch suppression. | Keep convention and identify baseline; do not rank differences smaller than noise. | Yes — one Python validation/comparison policy exported for all selectable baselines. |
| 7. Zero/failed baseline | PROBLEM | Original code discarded zero-time baselines, could substitute another engine or 1 ms, yet labeled requested baseline 1.00x. The baseline-label branch preceded the resolution guard. | **Fixed in CLI/Markdown:** retain chosen baseline even at zero for parity; either zero mean gives n/a below timer resolution, including baseline row. Failed baseline gives n/a baseline unavailable, without per-benchmark substitution. An unavailable requested engine still falls back once and records actual selected ID. | Yes — validated null speedups and explicit reason labels; zero expected checksum is valid. |
| 7. HTML ratios/parity | PROBLEM | Template independently computes ratios using mean-or-1 and mean-or-baseline fallbacks. Zero/missing times can become invented ratios or Infinity x slower; some views show mismatched-result ratios. Checksum fallback treats zero as absent and can equate null checksums. | Larger follow-up: share validated ratio/parity state across all views, explicitly handle null/zero and use gaps for unavailable values. **HTML remains unfixed.** | Yes — charts, both tables, parity and baseline switching use exported validation; missing/zero/invalid comparisons show no ratio. |
| 8. Two runs × three benchmarks | RISK | **NOT MEASURED:** both session means and spread for each of 01_arithmetic_loop, 06_string_slicing_concat and 12_package_resolver on both R8 and v8_turbofan (all six pairs). No harness benchmark run occurred. README examples are not audit evidence. | Later retain two sessions of raw samples with identical warmup/iteration settings. Report absolute mean difference and percentage spread = abs(mean2−mean1) / ((mean1+mean2)/2) × 100; zero denominator means unavailable. Record load/environment/versions/flags. | NOT MEASURED — only one full session was requested for this follow-up; no two-session spread claimed. |

## Follow-up implementation

Seven items are handled in separate commits on `audit/benchmark-accuracy`:

1. `4136518`: consume complete benchmark results in 06, 09, 11 and 12; semantic version precedence.
2. `3e5ecd9`: real property additions/deletion on escaping objects in 03.
3. `d23b8ed`: frozen expected checksums, all measured checksums/outcomes retained, nonzero exit for failed/unverified results.
4. `1916236`: selected JavaScript clock in every script and per-engine/result metadata. Clock-only source fingerprints refreshed without recomputing expected answers.
5. `030bebc`: empty-script startup/exit wall samples and separate report section; never subtracted.
6. `c6db2fd`: validated comparison values shared across CLI, Markdown, HTML charts/tables and baseline switches; generated HTML stays in the output directory.
7. This documentation commit: correct workload counts/descriptions, fresh-process warmup wording, current evidence and this Fixed column.

Workload constants are preserved: 03 uses 500,000 objects, 06 uses 200,000 iterations, 09 uses 1,500 broadcasts × 32 clients × 128 bytes, 11 uses 5,000 requests, and 12 uses 600 resolutions. More observable work and real shape transitions change the workload semantics; earlier checksum/timing examples are not comparable and were removed from README.

Expected answers were generated once with installed Node v26.15.0 and frozen in [benchmarks/expected.json](../benchmarks/expected.json). They are independent of the current comparison baseline, not independently implemented algorithm proofs. Regression tests exercise small reference cases and same-length content mutations. As with any finite checksum, collisions and legal equivalent optimizations remain possible.

Validation: `python3 -B -m unittest discover -s tests -v` — **33 tests passed**; `node tests/test_benchmarks.js` — content, SemVer, escaping shape-transition and clock checks passed. The HTML test executes the actual report script with DOM/Chart adapters, including charts, matrix/flat views, zero/missing/invalid data, expected checksum zero and baseline switching.

## Full-session evidence

The requested 12-benchmark, three-engine session completed on **2026-12-13 at 00:06:37 Africa/Cairo** (2026-12-12 22:06:37 UTC), with exit code **0**, in **305.901 seconds**. Defaults were two fresh-process warmups and five measured processes per engine/benchmark. The only additional reporting option was `--output-dir .scratch/full-suite` so generated files stayed in the ignored scratch directory.

```bash
R8_PATH=/path/to/r8/target/release/r8 python3 -B runner.py \
  --engines r8 v8_turbofan v8_jitless --baseline v8_turbofan \
  --benchmarks 01_arithmetic_loop 02_recursive_fibonacci \
    03_object_shape_transitions 04_typedarray_throughput 05_array_dynamic_ops \
    06_string_slicing_concat 07_crypto_hash 08_prime_sieve \
    09_websocket_broadcast 10_postgres_row_decode 11_express_pipeline \
    12_package_resolver --output-dir .scratch/full-suite
```

A separate deterministic inspection of saved JSON confirmed **36/36 PASS results and 180/180 measured checksums equal to expected.json**, with no measurement failures. All 72 benchmark warmup checksums also matched. The HTML embedded exactly the same report data as latest.json. There were 15 successful startup samples plus six startup conditioning runs. All three engines selected **performance.now**; Date.now is covered by capability-path tests, not by this session. Binary versions/SHA-256 were rechecked and matched the original environment evidence; NODE_OPTIONS was absent. All 12 manifest source fingerprints matched current files, and the startup fixture was zero bytes.

Empty-script whole-process startup/exit time:

- `v8_turbofan`: 51.39 ms mean, 3.29 ms sample stddev (five samples).
- `v8_jitless`: 50.52 ms mean, 1.08 ms sample stddev (five samples).

For every benchmark below, each cell gives **in-script mean / (empty-script mean ÷ in-script mean × 100)**. These percentages compare metric scales; they are not the startup fraction of a measured whole benchmark process and no startup is subtracted.

```text
ID                        v8_turbofan              v8_jitless
01        30.83 ms / 166.67%       62.16 ms / 81.28%
02        2.98 ms / 1727.37%      24.77 ms / 203.93%
03        106.01 ms / 48.47%      210.64 ms / 23.98%
04        4.37 ms / 1175.96%      22.94 ms / 220.26%
05        4.68 ms / 1098.51%      16.27 ms / 310.61%
06        36.16 ms / 142.10%       71.44 ms / 70.72%
07        9.51 ms / 540.37%       74.55 ms / 67.77%
08        5.56 ms / 924.20%      42.05 ms / 120.14%
09       127.99 ms / 40.15%      283.61 ms / 17.81%
10         1.11 ms / 4628.09%      21.13 ms / 239.06%
11        18.78 ms / 273.59%      36.31 ms / 139.15%
12        6.39 ms / 804.39%      17.06 ms / 296.09%
```

Some samples had substantial dispersion: Node default 01 was 30.83 ±18.18 ms (sample stddev). Short Node kernels and this variability limit precision; one session is not a reproducibility study. Two-session run-to-run spread remains **NOT MEASURED**.

Local evidence, intentionally excluded from Git: `.scratch/full-suite.log`, `.scratch/full-suite/latest.json`, `.scratch/full-suite/summary.md`, `.scratch/full-suite/report.html`, and `.scratch/expected-generation.json`. The committed numbers above preserve the session's essential evidence.


What readers should and should not conclude:

- PASS now means every requested measured iteration succeeded and equalled the frozen expected value, for baseline and comparison engines alike. All measured checksums/outcomes are retained; warmup outcomes are separate.
- Compare these exact synthetic kernels and binaries. Their names do not imply WebSocket, PostgreSQL, Express or package-manager service performance.
- Startup is a separate whole-process metric, including shutdown and parent overhead. It is not subtracted from in-script timing; its ratio to a kernel mean is a scale comparison between different scopes.
- JIT convergence, effective clock resolution, randomized ordering, build flags and two-session reproducibility remain unestablished. The full run below is one session; sample dispersion should be inspected.
