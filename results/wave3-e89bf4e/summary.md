# JavaScript Engines Benchmark Summary

Generated on Tue Dec 15 03:29:14 2026 with 5 measurement passes and 2 warmups.

Durations use in-script timers. JSON wall_samples/wall_stats include process startup, parsing, in-script warmup, output and shutdown; empty-script startup/exit wall time is measured separately below and never subtracted.

## Empty-script whole-process wall time

Includes launch, empty-file evaluation, shutdown and parent overhead. Same engine flags; separate fresh-process warmups and samples.

| Engine | Mean (ms) | Median (ms) | Stddev (ms) | Successful / requested |
|:---|---:|---:|---:|:---:|
| R8 (Rust V8) | 3.86 | 3.68 | 0.51 | 5 / 5 |
| Node (V8 / TurboFan JIT) | 47.08 | 47.01 | 0.47 | 5 / 5 |
| Node (V8 / Jitless Interpreter) | 47.08 | 46.51 | 1.31 | 5 / 5 |

## In-script workloads

| Benchmark | Author / Origin | Target | Type | VM Backend | Mean Duration | Median Duration | vs Baseline (Node (V8 / TurboFan JIT)) | Mathematical Checksum |
|:---|:---|:---|:---:|:---|:---:|:---:|:---:|:---:|
| `01_arithmetic_loop` | Google V8 Team & WebKit Authors | R8 (Rust V8) | **Engine** | Rust V8 | 2529.19 ms | 2518.53 ms | 160.47x slower | `93250007` (PASS) |
| `01_arithmetic_loop` | Google V8 Team & WebKit Authors | Node (V8 / TurboFan JIT) | **Runtime** | Google V8 C++ | 15.76 ms | 15.77 ms | 1.00x (Base) | `93250007` (PASS) |
| `01_arithmetic_loop` | Google V8 Team & WebKit Authors | Node (V8 / Jitless Interpreter) | **Runtime** | Google V8 C++ | 49.99 ms | 49.99 ms | 3.17x slower | `93250007` (PASS) |
| `02_recursive_fibonacci` | Computer Language Benchmarks Game (CLBG) | R8 (Rust V8) | **Engine** | Rust V8 | 1264.34 ms | 1266.16 ms | 441.84x slower | `514229` (PASS) |
| `02_recursive_fibonacci` | Computer Language Benchmarks Game (CLBG) | Node (V8 / TurboFan JIT) | **Runtime** | Google V8 C++ | 2.86 ms | 2.86 ms | 1.00x (Base) | `514229` (PASS) |
| `02_recursive_fibonacci` | Computer Language Benchmarks Game (CLBG) | Node (V8 / Jitless Interpreter) | **Runtime** | Google V8 C++ | 25.01 ms | 24.43 ms | 8.74x slower | `514229` (PASS) |
| `03_object_shape_transitions` | Google V8 Team (Lars Bak et al.) | R8 (Rust V8) | **Engine** | Rust V8 | 3199.22 ms | 3204.38 ms | 31.02x slower | `99206257` (PASS) |
| `03_object_shape_transitions` | Google V8 Team (Lars Bak et al.) | Node (V8 / TurboFan JIT) | **Runtime** | Google V8 C++ | 103.13 ms | 103.35 ms | 1.00x (Base) | `99206257` (PASS) |
| `03_object_shape_transitions` | Google V8 Team (Lars Bak et al.) | Node (V8 / Jitless Interpreter) | **Runtime** | Google V8 C++ | 128.18 ms | 128.04 ms | 1.24x slower | `99206257` (PASS) |
| `04_typedarray_throughput` | Khronos Group & Google V8 Team | R8 (Rust V8) | **Engine** | Rust V8 | 1756.63 ms | 1753.67 ms | 404.64x slower | `20570159` (PASS) |
| `04_typedarray_throughput` | Khronos Group & Google V8 Team | Node (V8 / TurboFan JIT) | **Runtime** | Google V8 C++ | 4.34 ms | 4.34 ms | 1.00x (Base) | `20570159` (PASS) |
| `04_typedarray_throughput` | Khronos Group & Google V8 Team | Node (V8 / Jitless Interpreter) | **Runtime** | Google V8 C++ | 22.95 ms | 22.90 ms | 5.29x slower | `20570159` (PASS) |
| `05_array_dynamic_ops` | Mozilla Kraken & Google Octane | R8 (Rust V8) | **Engine** | Rust V8 | 1057.74 ms | 1058.13 ms | 229.73x slower | `12635643` (PASS) |
| `05_array_dynamic_ops` | Mozilla Kraken & Google Octane | Node (V8 / TurboFan JIT) | **Runtime** | Google V8 C++ | 4.60 ms | 4.63 ms | 1.00x (Base) | `12635643` (PASS) |
| `05_array_dynamic_ops` | Mozilla Kraken & Google Octane | Node (V8 / Jitless Interpreter) | **Runtime** | Google V8 C++ | 15.98 ms | 15.99 ms | 3.47x slower | `12635643` (PASS) |
| `06_string_slicing_concat` | Apple WebKit SunSpider Team | R8 (Rust V8) | **Engine** | Rust V8 | 2031.74 ms | 2031.43 ms | 56.92x slower | `78814704` (PASS) |
| `06_string_slicing_concat` | Apple WebKit SunSpider Team | Node (V8 / TurboFan JIT) | **Runtime** | Google V8 C++ | 35.70 ms | 35.69 ms | 1.00x (Base) | `78814704` (PASS) |
| `06_string_slicing_concat` | Apple WebKit SunSpider Team | Node (V8 / Jitless Interpreter) | **Runtime** | Google V8 C++ | 67.69 ms | 67.96 ms | 1.90x slower | `78814704` (PASS) |
| `07_crypto_hash` | Glenn Fowler, Landon Curt Noll, Phong Vo | R8 (Rust V8) | **Engine** | Rust V8 | 4269.37 ms | 4245.69 ms | 450.71x slower | `70928648` (PASS) |
| `07_crypto_hash` | Glenn Fowler, Landon Curt Noll, Phong Vo | Node (V8 / TurboFan JIT) | **Runtime** | Google V8 C++ | 9.47 ms | 9.47 ms | 1.00x (Base) | `70928648` (PASS) |
| `07_crypto_hash` | Glenn Fowler, Landon Curt Noll, Phong Vo | Node (V8 / Jitless Interpreter) | **Runtime** | Google V8 C++ | 75.01 ms | 74.59 ms | 7.92x slower | `70928648` (PASS) |
| `08_prime_sieve` | Eratosthenes of Cyrene / CLBG | R8 (Rust V8) | **Engine** | Rust V8 | 3548.59 ms | 3561.85 ms | 995.61x slower | `50399398` (PASS) |
| `08_prime_sieve` | Eratosthenes of Cyrene / CLBG | Node (V8 / TurboFan JIT) | **Runtime** | Google V8 C++ | 3.56 ms | 3.53 ms | 1.00x (Base) | `50399398` (PASS) |
| `08_prime_sieve` | Eratosthenes of Cyrene / CLBG | Node (V8 / Jitless Interpreter) | **Runtime** | Google V8 C++ | 39.60 ms | 39.60 ms | 11.11x slower | `50399398` (PASS) |
| `09_websocket_broadcast` | Jarred Sumner & Oven Team (Bun) | R8 (Rust V8) | **Engine** | Rust V8 | 14502.94 ms | 14571.79 ms | 116.43x slower | `88084707` (PASS) |
| `09_websocket_broadcast` | Jarred Sumner & Oven Team (Bun) | Node (V8 / TurboFan JIT) | **Runtime** | Google V8 C++ | 124.57 ms | 124.55 ms | 1.00x (Base) | `88084707` (PASS) |
| `09_websocket_broadcast` | Jarred Sumner & Oven Team (Bun) | Node (V8 / Jitless Interpreter) | **Runtime** | Google V8 C++ | 277.52 ms | 277.09 ms | 2.23x slower | `88084707` (PASS) |
| `10_postgres_row_decode` | Jarred Sumner & Oven Team (Bun) | R8 (Rust V8) | **Engine** | Rust V8 | 558.20 ms | 558.86 ms | 738.27x slower | `49791685` (PASS) |
| `10_postgres_row_decode` | Jarred Sumner & Oven Team (Bun) | Node (V8 / TurboFan JIT) | **Runtime** | Google V8 C++ | 0.76 ms | 0.76 ms | 1.00x (Base) | `49791685` (PASS) |
| `10_postgres_row_decode` | Jarred Sumner & Oven Team (Bun) | Node (V8 / Jitless Interpreter) | **Runtime** | Google V8 C++ | 16.85 ms | 16.45 ms | 22.28x slower | `49791685` (PASS) |
| `11_express_pipeline` | Jarred Sumner & Oven Team (Bun) | R8 (Rust V8) | **Engine** | Rust V8 | 1052.55 ms | 1052.64 ms | 57.82x slower | `66462476` (PASS) |
| `11_express_pipeline` | Jarred Sumner & Oven Team (Bun) | Node (V8 / TurboFan JIT) | **Runtime** | Google V8 C++ | 18.20 ms | 18.16 ms | 1.00x (Base) | `66462476` (PASS) |
| `11_express_pipeline` | Jarred Sumner & Oven Team (Bun) | Node (V8 / Jitless Interpreter) | **Runtime** | Google V8 C++ | 35.05 ms | 35.05 ms | 1.93x slower | `66462476` (PASS) |
| `12_package_resolver` | Jarred Sumner & Oven Team (Bun) | R8 (Rust V8) | **Engine** | Rust V8 | 888.45 ms | 888.74 ms | 141.03x slower | `45126045` (PASS) |
| `12_package_resolver` | Jarred Sumner & Oven Team (Bun) | Node (V8 / TurboFan JIT) | **Runtime** | Google V8 C++ | 6.30 ms | 6.29 ms | 1.00x (Base) | `45126045` (PASS) |
| `12_package_resolver` | Jarred Sumner & Oven Team (Bun) | Node (V8 / Jitless Interpreter) | **Runtime** | Google V8 C++ | 16.99 ms | 16.98 ms | 2.70x slower | `45126045` (PASS) |
