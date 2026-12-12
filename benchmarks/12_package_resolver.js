// Benchmark 12: Package Dependency Tree & SemVer Resolver
// -------------------------------------------------------------------------------------
// Source & Attribution: Bun Benchmark Suite (https://github.com/oven-sh/bun/tree/main/bench)
// Upstream Reference: bench/package-resolve / bench/install
// Author: Jarred Sumner (@Jarred-Sumner) and the Oven team (oven-sh)
// Ported to self-contained ECMAScript with deterministic mathematical checksum validation.
// -------------------------------------------------------------------------------------
// Tests DAG dependency graph building, SemVer range matching, deduplication, and topological sort.

var log = typeof console !== "undefined" && console.log ? console.log : print;
var clock = typeof performance !== "undefined" && performance.now ? "performance.now" : "Date.now";
var now = clock === "performance.now" ? function() { return performance.now(); } : Date.now;

var RESOLUTIONS = 600;
var MOD = 100000007;

// Simulated package registry with available versions and their transitive dependencies
var REGISTRY = {
    "next": { "13.4.0": ["react", "react-dom", "swr"], "13.4.19": ["react", "react-dom", "swr", "postcss"] },
    "react": { "18.2.0": [], "18.3.1": [] },
    "react-dom": { "18.2.0": ["react"], "18.3.1": ["react"] },
    "typescript": { "5.1.3": [], "5.2.2": [] },
    "tailwind": { "3.3.0": ["postcss", "autoprefixer"], "3.3.3": ["postcss", "autoprefixer"] },
    "postcss": { "8.4.21": ["picocolors", "source-map-js"], "8.4.27": ["picocolors", "source-map-js"] },
    "autoprefixer": { "10.4.14": ["postcss", "browserslist"], "10.4.15": ["postcss", "browserslist"] },
    "browserslist": { "4.21.9": ["caniuse-lite", "electron-to-chromium"], "4.21.10": ["caniuse-lite", "electron-to-chromium"] },
    "caniuse-lite": { "1.0.30001500": [], "1.0.30001517": [] },
    "electron-to-chromium": { "1.4.450": [], "1.4.468": [] },
    "picocolors": { "1.0.0": [] },
    "source-map-js": { "1.0.2": [] },
    "swr": { "2.2.0": ["react"], "2.2.1": ["react"] },
    "zod": { "3.21.4": [], "3.22.2": [] },
    "prisma": { "5.0.0": ["@prisma/client"], "5.1.1": ["@prisma/client"] },
    "@prisma/client": { "5.0.0": [], "5.1.1": [] },
    "trpc": { "10.35.0": ["react", "zod"], "10.37.1": ["react", "zod"] }
};

var ROOT_DEPS = [
    "next", "react", "react-dom", "typescript", "tailwind",
    "postcss", "autoprefixer", "zod", "prisma", "trpc"
];

// SemVer 2.0.0 precedence for valid versions; build metadata has no precedence.
function parseSemver(version) {
    var match = /^(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)(?:-([0-9A-Za-z-]+(?:\.[0-9A-Za-z-]+)*))?(?:\+[0-9A-Za-z-]+(?:\.[0-9A-Za-z-]+)*)?$/.exec(version);
    if (!match) throw new Error("Invalid semantic version: " + version);
    var pre = match[4] ? match[4].split(".") : [];
    for (var i = 0; i < pre.length; i = i + 1) {
        if (/^[0-9]+$/.test(pre[i]) && pre[i].length > 1 && pre[i].charAt(0) === "0") {
            throw new Error("Invalid numeric prerelease: " + version);
        }
    }
    return { core: [match[1], match[2], match[3]], pre: pre };
}

function compareNumericIdentifiers(a, b) {
    // Compare decimal strings without losing precision on large identifiers.
    if (a.length !== b.length) return a.length < b.length ? -1 : 1;
    return a === b ? 0 : (a < b ? -1 : 1);
}

function compareSemver(a, b) {
    var left = parseSemver(a);
    var right = parseSemver(b);
    for (var i = 0; i < 3; i = i + 1) {
        var difference = compareNumericIdentifiers(left.core[i], right.core[i]);
        if (difference !== 0) return difference;
    }
    if (left.pre.length === 0 || right.pre.length === 0) {
        return left.pre.length === right.pre.length ? 0 : (left.pre.length === 0 ? 1 : -1);
    }
    for (var i = 0; i < left.pre.length && i < right.pre.length; i = i + 1) {
        var x = left.pre[i], y = right.pre[i];
        if (x === y) continue;
        var xNumeric = /^[0-9]+$/.test(x), yNumeric = /^[0-9]+$/.test(y);
        if (xNumeric && yNumeric) return compareNumericIdentifiers(x, y);
        if (xNumeric !== yNumeric) return xNumeric ? -1 : 1;
        return x < y ? -1 : 1;
    }
    return left.pre.length === right.pre.length ? 0 : (left.pre.length < right.pre.length ? -1 : 1);
}

function hashPackageOrder(order, resolved, mod) {
    var hash = order.length * 17;
    for (var i = 0; i < order.length; i = i + 1) {
        var entry = order[i] + "@" + resolved[order[i]] + "\n";
        for (var c = 0; c < entry.length; c = c + 1) {
            hash = (hash * 31 + entry.charCodeAt(c)) % mod;
        }
    }
    return hash;
}

function resolveOnePackage(pkg, resolved, queue, registry) {
    if (resolved[pkg]) {
        return;
    }
    var versions = registry[pkg];
    if (!versions) {
        return;
    }
    var verList = Object.keys(versions);
    verList.sort(compareSemver);
    var chosenVer = verList[verList.length - 1];
    resolved[pkg] = chosenVer;

    var deps = versions[chosenVer];
    if (deps) {
        for (var d = 0; d < deps.length; d = d + 1) {
            var depName = deps[d];
            if (!resolved[depName]) {
                queue.push(depName);
            }
        }
    }
}

function resolveDependencies(rootDeps, registry) {
    var resolved = {};
    var queue = rootDeps.slice();

    var head = 0;
    while (head < queue.length) {
        var pkg = queue[head];
        head = head + 1;
        resolveOnePackage(pkg, resolved, queue, registry);
    }

    return resolved;
}

function visitNode(node, resolved, registry, visited, sorted) {
    if (visited[node]) {
        return;
    }
    visited[node] = true;

    var ver = resolved[node];
    if (ver && registry[node] && registry[node][ver]) {
        var deps = registry[node][ver];
        for (var i = 0; i < deps.length; i = i + 1) {
            if (resolved[deps[i]]) {
                visitNode(deps[i], resolved, registry, visited, sorted);
            }
        }
    }
    sorted.push(node);
}

function topologicalSort(resolved, registry) {
    var sorted = [];
    var visited = {};

    var names = Object.keys(resolved);
    names.sort();

    for (var i = 0; i < names.length; i = i + 1) {
        visitNode(names[i], resolved, registry, visited, sorted);
    }

    return sorted;
}

function runPackageResolver(resolutions, mod) {
    var checksum = 0;

    for (var r = 0; r < resolutions; r = r + 1) {
        var resolved = resolveDependencies(ROOT_DEPS, REGISTRY);
        var order = topologicalSort(resolved, REGISTRY);

        // Observe complete names and chosen versions in installation order.
        var passHash = hashPackageOrder(order, resolved, mod);
        checksum = (((checksum + passHash + r) % mod) + mod) % mod;
    }

    return checksum;
}

// In-engine warmup
runPackageResolver(20, MOD);

var start = now();
var checksum = runPackageResolver(RESOLUTIONS, MOD);
var end = now();
var duration = end - start;

log("BENCHMARK_OUTPUT:" + JSON.stringify({
    name: "12_package_resolver",
    category: "Graphs & Resolution",
    duration_ms: duration,
    clock: clock,
    checksum: checksum
}));
