// Benchmark 02: Recursive Fibonacci
// -------------------------------------------------------------------------------------
// Source & Attribution: The Computer Language Benchmarks Game (CLBG)
// Upstream Reference: https://benchmarksgame-team.pages.debian.net/benchmarksgame/
// Author: Computer Language Benchmarks Game Contributors & Classic Algorithm
// Ported to self-contained ECMAScript with deterministic mathematical checksum validation.
// -------------------------------------------------------------------------------------
// Tests call stack allocation, function frame prologue/epilogue, and recursion throughput.

var log = typeof console !== "undefined" && console.log ? console.log : print;
var clock = typeof performance !== "undefined" && performance.now ? "performance.now" : "Date.now";
var now = clock === "performance.now" ? function() { return performance.now(); } : Date.now;

function fib(n) {
    if (n <= 1) return n;
    return fib(n - 1) + fib(n - 2);
}

// In-engine warmup
fib(15);

var start = now();
var result = fib(29);
var end = now();
var duration = end - start;

log("BENCHMARK_OUTPUT:" + JSON.stringify({
    name: "02_recursive_fibonacci",
    category: "Call Stack & Recursion",
    duration_ms: duration,
    clock: clock,
    checksum: result
}));
