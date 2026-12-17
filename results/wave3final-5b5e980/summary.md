# JavaScript Engines Benchmark Summary

Generated on Wed Dec 16 23:37:44 2026 with 5 measurement passes and 2 warmups.

Durations use in-script timers. JSON wall_samples/wall_stats include process startup, parsing, in-script warmup, output and shutdown; empty-script startup/exit wall time is measured separately below and never subtracted.

## Empty-script whole-process wall time

Includes launch, empty-file evaluation, shutdown and parent overhead. Same engine flags; separate fresh-process warmups and samples.

| Engine | Mean (ms) | Median (ms) | Stddev (ms) | Successful / requested |
|:---|---:|---:|---:|:---:|
| R8 (Rust V8) | 6.31 | 6.00 | 1.11 | 5 / 5 |
| Node (V8 / TurboFan JIT) | 44.87 | 44.77 | 0.43 | 5 / 5 |
| Node (V8 / Jitless Interpreter) | 45.57 | 45.38 | 0.92 | 5 / 5 |

## In-script workloads

| Benchmark | Author / Origin | Target | Type | VM Backend | Mean Duration | Median Duration | vs Baseline (Node (V8 / TurboFan JIT)) | Mathematical Checksum |
|:---|:---|:---|:---:|:---|:---:|:---:|:---:|:---:|
| `01_arithmetic_loop` | Google V8 Team & WebKit Authors | R8 (Rust V8) | **Engine** | Rust V8 | 2500.35 ms | 2503.66 ms | 174.94x slower | `93250007` (PASS) |
| `01_arithmetic_loop` | Google V8 Team & WebKit Authors | Node (V8 / TurboFan JIT) | **Runtime** | Google V8 C++ | 14.29 ms | 14.28 ms | 1.00x (Base) | `93250007` (PASS) |
| `01_arithmetic_loop` | Google V8 Team & WebKit Authors | Node (V8 / Jitless Interpreter) | **Runtime** | Google V8 C++ | 50.70 ms | 50.26 ms | 3.55x slower | `93250007` (PASS) |
| `02_recursive_fibonacci` | Computer Language Benchmarks Game (CLBG) | R8 (Rust V8) | **Engine** | Rust V8 | 1303.19 ms | 1311.28 ms | 462.67x slower | `514229` (PASS) |
| `02_recursive_fibonacci` | Computer Language Benchmarks Game (CLBG) | Node (V8 / TurboFan JIT) | **Runtime** | Google V8 C++ | 2.82 ms | 2.81 ms | 1.00x (Base) | `514229` (PASS) |
| `02_recursive_fibonacci` | Computer Language Benchmarks Game (CLBG) | Node (V8 / Jitless Interpreter) | **Runtime** | Google V8 C++ | 24.91 ms | 24.14 ms | 8.84x slower | `514229` (PASS) |
| `03_object_shape_transitions` | Google V8 Team (Lars Bak et al.) | R8 (Rust V8) | **Engine** | Rust V8 | 3217.75 ms | 3212.12 ms | 32.83x slower | `99206257` (PASS) |
| `03_object_shape_transitions` | Google V8 Team (Lars Bak et al.) | Node (V8 / TurboFan JIT) | **Runtime** | Google V8 C++ | 98.01 ms | 100.72 ms | 1.00x (Base) | `99206257` (PASS) |
| `03_object_shape_transitions` | Google V8 Team (Lars Bak et al.) | Node (V8 / Jitless Interpreter) | **Runtime** | Google V8 C++ | 124.07 ms | 122.31 ms | 1.27x slower | `99206257` (PASS) |
| `04_typedarray_throughput` | Khronos Group & Google V8 Team | R8 (Rust V8) | **Engine** | Rust V8 | 1754.20 ms | 1748.51 ms | 439.43x slower | `20570159` (PASS) |
| `04_typedarray_throughput` | Khronos Group & Google V8 Team | Node (V8 / TurboFan JIT) | **Runtime** | Google V8 C++ | 3.99 ms | 3.98 ms | 1.00x (Base) | `20570159` (PASS) |
| `04_typedarray_throughput` | Khronos Group & Google V8 Team | Node (V8 / Jitless Interpreter) | **Runtime** | Google V8 C++ | 22.90 ms | 22.87 ms | 5.74x slower | `20570159` (PASS) |
| `05_array_dynamic_ops` | Mozilla Kraken & Google Octane | R8 (Rust V8) | **Engine** | Rust V8 | 1047.12 ms | 1050.18 ms | 248.68x slower | `12635643` (PASS) |
| `05_array_dynamic_ops` | Mozilla Kraken & Google Octane | Node (V8 / TurboFan JIT) | **Runtime** | Google V8 C++ | 4.21 ms | 4.19 ms | 1.00x (Base) | `12635643` (PASS) |
| `05_array_dynamic_ops` | Mozilla Kraken & Google Octane | Node (V8 / Jitless Interpreter) | **Runtime** | Google V8 C++ | 15.82 ms | 15.79 ms | 3.76x slower | `12635643` (PASS) |
| `06_string_slicing_concat` | Apple WebKit SunSpider Team | R8 (Rust V8) | **Engine** | Rust V8 | 2021.53 ms | 2030.75 ms | 58.20x slower | `78814704` (PASS) |
| `06_string_slicing_concat` | Apple WebKit SunSpider Team | Node (V8 / TurboFan JIT) | **Runtime** | Google V8 C++ | 34.73 ms | 34.69 ms | 1.00x (Base) | `78814704` (PASS) |
| `06_string_slicing_concat` | Apple WebKit SunSpider Team | Node (V8 / Jitless Interpreter) | **Runtime** | Google V8 C++ | 68.13 ms | 68.17 ms | 1.96x slower | `78814704` (PASS) |
| `07_crypto_hash` | Glenn Fowler, Landon Curt Noll, Phong Vo | R8 (Rust V8) | **Engine** | Rust V8 | 4274.71 ms | 4268.04 ms | 493.47x slower | `70928648` (PASS) |
| `07_crypto_hash` | Glenn Fowler, Landon Curt Noll, Phong Vo | Node (V8 / TurboFan JIT) | **Runtime** | Google V8 C++ | 8.66 ms | 8.65 ms | 1.00x (Base) | `70928648` (PASS) |
| `07_crypto_hash` | Glenn Fowler, Landon Curt Noll, Phong Vo | Node (V8 / Jitless Interpreter) | **Runtime** | Google V8 C++ | 74.08 ms | 73.92 ms | 8.55x slower | `70928648` (PASS) |
| `08_prime_sieve` | Eratosthenes of Cyrene / CLBG | R8 (Rust V8) | **Engine** | Rust V8 | 3499.94 ms | 3502.31 ms | 1007.61x slower | `50399398` (PASS) |
| `08_prime_sieve` | Eratosthenes of Cyrene / CLBG | Node (V8 / TurboFan JIT) | **Runtime** | Google V8 C++ | 3.47 ms | 3.42 ms | 1.00x (Base) | `50399398` (PASS) |
| `08_prime_sieve` | Eratosthenes of Cyrene / CLBG | Node (V8 / Jitless Interpreter) | **Runtime** | Google V8 C++ | 39.27 ms | 39.22 ms | 11.31x slower | `50399398` (PASS) |
| `09_websocket_broadcast` | Jarred Sumner & Oven Team (Bun) | R8 (Rust V8) | **Engine** | Rust V8 | 14469.58 ms | 14436.89 ms | 120.23x slower | `88084707` (PASS) |
| `09_websocket_broadcast` | Jarred Sumner & Oven Team (Bun) | Node (V8 / TurboFan JIT) | **Runtime** | Google V8 C++ | 120.35 ms | 120.02 ms | 1.00x (Base) | `88084707` (PASS) |
| `09_websocket_broadcast` | Jarred Sumner & Oven Team (Bun) | Node (V8 / Jitless Interpreter) | **Runtime** | Google V8 C++ | 275.28 ms | 275.35 ms | 2.29x slower | `88084707` (PASS) |
| `10_postgres_row_decode` | Jarred Sumner & Oven Team (Bun) | R8 (Rust V8) | **Engine** | Rust V8 | 561.61 ms | 561.35 ms | 758.52x slower | `49791685` (PASS) |
| `10_postgres_row_decode` | Jarred Sumner & Oven Team (Bun) | Node (V8 / TurboFan JIT) | **Runtime** | Google V8 C++ | 0.74 ms | 0.74 ms | 1.00x (Base) | `49791685` (PASS) |
| `10_postgres_row_decode` | Jarred Sumner & Oven Team (Bun) | Node (V8 / Jitless Interpreter) | **Runtime** | Google V8 C++ | 16.87 ms | 17.37 ms | 22.79x slower | `49791685` (PASS) |
| `11_express_pipeline` | Jarred Sumner & Oven Team (Bun) | R8 (Rust V8) | **Engine** | Rust V8 | 1044.24 ms | 1043.71 ms | 59.31x slower | `66462476` (PASS) |
| `11_express_pipeline` | Jarred Sumner & Oven Team (Bun) | Node (V8 / TurboFan JIT) | **Runtime** | Google V8 C++ | 17.61 ms | 17.53 ms | 1.00x (Base) | `66462476` (PASS) |
| `11_express_pipeline` | Jarred Sumner & Oven Team (Bun) | Node (V8 / Jitless Interpreter) | **Runtime** | Google V8 C++ | 35.06 ms | 35.05 ms | 1.99x slower | `66462476` (PASS) |
| `12_package_resolver` | Jarred Sumner & Oven Team (Bun) | R8 (Rust V8) | **Engine** | Rust V8 | 885.86 ms | 882.65 ms | 146.21x slower | `45126045` (PASS) |
| `12_package_resolver` | Jarred Sumner & Oven Team (Bun) | Node (V8 / TurboFan JIT) | **Runtime** | Google V8 C++ | 6.06 ms | 6.04 ms | 1.00x (Base) | `45126045` (PASS) |
| `12_package_resolver` | Jarred Sumner & Oven Team (Bun) | Node (V8 / Jitless Interpreter) | **Runtime** | Google V8 C++ | 16.82 ms | 16.80 ms | 2.78x slower | `45126045` (PASS) |
