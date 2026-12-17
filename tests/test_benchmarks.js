"use strict";
const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const vm = require("node:vm");

function load(name) {
    const source = fs.readFileSync(path.join(__dirname, "..", "benchmarks", name + ".js"), "utf8");
    const context = vm.createContext({ console, performance });
    // Test definitions with small inputs, without running production warmups/workloads.
    vm.runInContext(source.split("// In-engine warmup")[0], context, { timeout: 5000 });
    return context;
}
function hash(text, mod, initial = 0) {
    let value = initial;
    for (let i = 0; i < text.length; i++) value = (value * 31 + text.charCodeAt(i)) % mod;
    return value;
}

const strings = load("06_string_slicing_concat");
assert.equal(strings.ITERATIONS, 200000);
let produced = "";
const alphabet = "0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ";
for (let i = 0; i < 1000; i++) produced += alphabet.substring(i % 20, i % 20 + 8);
assert.equal(strings.runStringConcat(1000, strings.MOD), hash(produced, strings.MOD));
const changed = vm.createContext({ console, performance });
const stringSource = fs.readFileSync(path.join(__dirname, "../benchmarks/06_string_slicing_concat.js"), "utf8");
vm.runInContext(stringSource.split("// In-engine warmup")[0].replace(alphabet, alphabet.replace("a", "!")), changed);
assert.notEqual(changed.runStringConcat(1000, changed.MOD), strings.runStringConcat(1000, strings.MOD));

const sockets = load("09_websocket_broadcast");
assert.equal(sockets.BROADCASTS, 1500);
assert.equal(sockets.CLIENT_COUNT, 32);
assert.equal(sockets.PAYLOAD_SIZE, 128);
sockets.CLIENT_COUNT = 1;
const payload = Uint8Array.from({ length: 128 }, (_, i) => i);
const clients = [new Uint8Array(128)];
const original = sockets.dispatchToClients(0, payload, clients, 0, sockets.MOD);
let expected = 0;
for (const byte of payload) expected = (expected * 31 + byte) % sockets.MOD;
assert.equal(original, expected);
for (let i = 0; i < 128; i++) {
    payload[i] ^= 1;
    assert.notEqual(sockets.dispatchToClients(0, payload, clients, 0, sockets.MOD), original, "byte " + i);
    payload[i] ^= 1;
}

const http = load("11_express_pipeline");
assert.equal(http.REQUESTS, 5000);
const response = { statusCode: 200, headers: { "content-type": "text/plain", "x-test": "one" }, body: "abc" };
const text = http.formatHttpResponse(response);
assert.ok(text.includes("x-test: one\r\n"));
assert.ok(text.endsWith("\r\n\r\nabc"));
const pipelineChecksum = http.runExpressBenchmark(3, http.MOD);
const originalPipeline = http.processPipeline;
http.processPipeline = function(req, i) {
    const res = originalPipeline(req, i);
    res.body = res.body.replace("ok", "NO");
    return res;
};
assert.notEqual(http.runExpressBenchmark(3, http.MOD), pipelineChecksum, "same-length body mutation");
http.processPipeline = function(req, i) {
    const res = originalPipeline(req, i);
    res.headers["access-control-allow-origin"] = "!";
    return res;
};
assert.notEqual(http.runExpressBenchmark(3, http.MOD), pipelineChecksum, "same-length header mutation");

const resolver = load("12_package_resolver");
assert.equal(resolver.RESOLUTIONS, 600);
assert.ok(resolver.compareSemver("4.21.10", "4.21.9") > 0);
const ordered = ["1.0.0-alpha", "1.0.0-alpha.1", "1.0.0-alpha.beta", "1.0.0-beta",
    "1.0.0-beta.2", "1.0.0-beta.11", "1.0.0-rc.1", "1.0.0"];
for (let i = 1; i < ordered.length; i++) {
    assert.ok(resolver.compareSemver(ordered[i - 1], ordered[i]) < 0);
    assert.ok(resolver.compareSemver(ordered[i], ordered[i - 1]) > 0);
}
assert.equal(resolver.compareSemver("1.2.3+build.1", "1.2.3+build.2"), 0);
assert.ok(resolver.compareSemver("9007199254740993.0.0", "9007199254740992.0.0") > 0);
for (const invalid of ["01.0.0", "1.0", "1.0.0-01", "1.0.0-"]) {
    assert.throws(() => resolver.compareSemver(invalid, "1.0.0"));
}
assert.equal(resolver.resolveDependencies(resolver.ROOT_DEPS, resolver.REGISTRY).browserslist, "4.21.10");
assert.notEqual(resolver.hashPackageOrder(["aaaa"], { aaaa: "1.2.3" }, resolver.MOD),
    resolver.hashPackageOrder(["aaab"], { aaab: "1.2.3" }, resolver.MOD));
assert.notEqual(resolver.hashPackageOrder(["aaaa"], { aaaa: "1.2.3" }, resolver.MOD),
    resolver.hashPackageOrder(["aaaa"], { aaaa: "1.2.4" }, resolver.MOD));
const resolvedChecksum = resolver.runPackageResolver(2, resolver.MOD);
resolver.REGISTRY.react["18.3.2"] = [];
assert.notEqual(resolver.runPackageResolver(2, resolver.MOD), resolvedChecksum);
const shapes = load("03_object_shape_transitions");
assert.equal(shapes.ITERATIONS, 500000);
let shapeExpected = 0;
for (let i = 0; i < 24; i++) shapeExpected = (shapeExpected + i + 3 * i + (i ^ 7) + 1) % shapes.MOD;
assert.equal(shapes.runObjectShapes(24, shapes.MOD), shapeExpected);
assert.equal(shapes.shapeObjects.length, 24);
shapes.shapeObjects.forEach((obj, i) => {
    assert.equal(obj.x, i);
    assert.equal(obj.sum, 3 * i);
    assert.equal(obj.z, i ^ 7);
    assert.equal("y" in obj, false);
});
for (const name of fs.readdirSync(path.join(__dirname, "../benchmarks")).filter(
        name => /^\\d\\d_/.test(name) && !/^12_test/.test(name) && name.endsWith(".js"))) {
    const source = fs.readFileSync(path.join(__dirname, "../benchmarks", name), "utf8");
    for (const hasPerformance of [true, false]) {
        let payload;
        const context = vm.createContext({
            console: { log: text => payload = JSON.parse(text.split("BENCHMARK_OUTPUT:")[1]) },
            performance: hasPerformance ? { now: () => 123.25 } : undefined,
        });
        vm.runInContext(source.split("// In-engine warmup")[0], context);
        assert.equal(context.clock, hasPerformance ? "performance.now" : "Date.now");
        // Exercise each script's actual output serialization without its full workload.
        const output = source.slice(source.indexOf('log("BENCHMARK_OUTPUT:'));
        vm.runInContext("var duration = 0, checksum = 1, sum = 1, total = 1, result = 1, primeSum = 1;\\n"
            .replace("\\\\n", "\\n") + output, context);
        assert.equal(payload.clock, context.clock);
    }
}
console.log("Benchmark content, SemVer, shape transition and clock checks passed");
