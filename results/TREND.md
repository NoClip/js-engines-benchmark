# r8 speed trend, one row per wave

Run after every r8 wave is merged: r8 release build from main, `python3 runner.py --engines r8 v8_turbofan v8_jitless --baseline v8_turbofan`, the 12 benchmarks (owner's `12_test*.js` left out), idle machine, 2 warm-ups and 5 measured rounds.

Ratio = r8 mean time / V8 jitless mean time (lower is better). Rows before the accuracy audit are not comparable and are left out: the audit changed several workloads.

| Wave | r8 commit | Date | Test262 PASS (of 205,988) | 01 | 02 | 03 | 04 | 05 | 06 | 07 | 08 | 09 | 10 | 11 | 12 | Range |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| 3 | e89bf4e | 2026-12-15 | 133,426 (64.8%) | 51× | 51× | 25× | 77× | 66× | 30× | 57× | 90× | 52× | 33× | 30× | 52× | 25–90× |
| 3 final | 5b5e980 | 2026-12-17 | 133,434 (64.8%) | 49× | 52× | 26× | 77× | 66× | 30× | 58× | 89× | 53× | 33× | 30× | 53× | 26–89× |

## Wave 3 raw times (ms, mean)

| Benchmark | r8 | V8 jitless | V8 TurboFan |
|---|---:|---:|---:|
| 01 arithmetic loop | 2529 | 50.0 | 15.8 |
| 02 recursive fibonacci | 1264 | 25.0 | 2.86 |
| 03 object shape transitions | 3199 | 128 | 103 |
| 04 typed array throughput | 1757 | 23.0 | 4.34 |
| 05 array dynamic ops | 1058 | 16.0 | 4.60 |
| 06 string slicing/concat | 2032 | 67.7 | 35.7 |
| 07 crypto hash | 4269 | 75.0 | 9.47 |
| 08 prime sieve | 3549 | 39.6 | 3.56 |
| 09 websocket broadcast | 14503 | 278 | 125 |
| 10 postgres row decode | 558 | 16.9 | 0.76 |
| 11 express pipeline | 1053 | 35.1 | 18.2 |
| 12 package resolver | 888 | 17.0 | 6.30 |

All 12 checksums PASS for every engine. Full data: `results/wave3-e89bf4e/` (latest.json, summary.md, report.html). Test262 data: r8 `target/test262-wave3/counts.md`.

## Wave 3 final vs wave 3 (r8 mean ms)

Rule: flag any benchmark more than 10% slower. None is; the largest change is 02 at +3.1%, inside normal run-to-run noise.

| Benchmark | Wave 3 (e89bf4e) | Wave 3 final (5b5e980) | Change |
|---|---:|---:|---:|
| 01 | 2529 | 2500 | -1.1% |
| 02 | 1264 | 1303 | +3.1% |
| 03 | 3199 | 3218 | +0.6% |
| 04 | 1757 | 1754 | -0.2% |
| 05 | 1058 | 1047 | -1.0% |
| 06 | 2032 | 2022 | -0.5% |
| 07 | 4269 | 4275 | +0.1% |
| 08 | 3549 | 3500 | -1.4% |
| 09 | 14503 | 14470 | -0.2% |
| 10 | 558 | 562 | +0.6% |
| 11 | 1053 | 1044 | -0.8% |
| 12 | 888 | 886 | -0.2% |

Full data: `results/wave3final-5b5e980/`. Test262 data: r8 `target/test262-wave3final/`.
