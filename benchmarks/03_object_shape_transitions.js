// Benchmark 03: Object Shape Transitions & Inline Cache
// -------------------------------------------------------------------------------------
// Source & Attribution: Google V8 Engine Team (Hidden Classes & Maps Architecture)
// Upstream Reference: https://github.com/v8/v8 (test/js-perf-test/Maps)
// Author: Google V8 Team (Lars Bak, Kasper Lund et al.)
// Ported to self-contained ECMAScript with deterministic mathematical checksum validation.
// -------------------------------------------------------------------------------------
// Tests object allocation, Map (hidden class) transitions, and inline cache throughput.

var log = typeof console !== "undefined" && console.log ? console.log : print;
var clock = typeof performance !== "undefined" && performance.now ? "performance.now" : "Date.now";
var now = clock === "performance.now" ? function() { return performance.now(); } : Date.now;

var ITERATIONS = 500000;
var MOD = 100000007;

// Retain objects globally so their identity and transitioned properties escape.
var shapeObjects = [];

function runObjectShapes(n, mod) {
    var objects = new Array(n);
    shapeObjects = objects;
    for (var i = 0; i < n; i = i + 1) {
        objects[i] = { x: i, y: i * 2 };
    }
    for (var i = 0; i < n; i = i + 1) {
        var obj = objects[i];
        obj.sum = obj.x + obj.y; // Add a property.
        delete obj.y;           // Remove a property.
        obj.z = obj.x ^ 7;      // Add another property after deletion.
    }
    var total = 0;
    for (var i = 0; i < n; i = i + 1) {
        var obj = objects[i];
        total = (total + obj.x + obj.sum + obj.z + ("y" in obj ? 17 : 1)) % mod;
    }
    return total;
}

// In-engine warmup
runObjectShapes(10000, MOD);

var start = now();
var total = runObjectShapes(ITERATIONS, MOD);
var end = now();
var duration = end - start;

log("BENCHMARK_OUTPUT:" + JSON.stringify({
    name: "03_object_shape_transitions",
    category: "Objects & Shapes",
    duration_ms: duration,
    clock: clock,
    checksum: total
}));
