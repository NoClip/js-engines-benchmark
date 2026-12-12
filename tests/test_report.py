"""Exercise the actual report script with a minimal DOM and Chart adapter in Node."""
import json
from pathlib import Path
import subprocess
import unittest

import runner


class ReportTests(unittest.TestCase):
    def test_all_views_and_baselines_use_exported_validation(self):
        def result(mean=2, status="PASS", checksum=0, error=None):
            return {"mean": mean, "median": mean, "std_dev": 0, "checksum": checksum,
                    "checksum_status": status, "error": error}
        cases = {
            "positive": {"r8": result(4), "v8_turbofan": result(2)},
            "zero-target": {"r8": result(0), "v8_turbofan": result(2)},
            "zero-baseline": {"r8": result(4), "v8_turbofan": result(0)},
            "mismatch": {"r8": result(4, "MISMATCH", 99), "v8_turbofan": result(2)},
            "failed": {"r8": result(0, "FAIL", None, "failure"), "v8_turbofan": result(2)},
            "missing-target": {"v8_turbofan": result(2)},
            "missing-base": {"r8": result(4)},
            "unverified": {"r8": result(4, "UNVERIFIED"), "v8_turbofan": result(2)},
            "null-checksums": {"r8": result(2, "UNVERIFIED", None),
                               "v8_turbofan": result(2, "UNVERIFIED", None)},
        }
        for rows in cases.values():
            for engine_id, row in rows.items():
                row["comparisons"] = {
                    base: runner.validated_comparison(row, rows.get(base), engine_id == base)
                    for base in ["r8", "v8_turbofan"]
                }
        # Deliberately nonformatted label proves the HTML consumes the exported value.
        cases["positive"]["r8"]["comparisons"]["v8_turbofan"]["label"] = "server supplied label"
        data = {
            "timestamp": 0, "config": {"baseline": "v8_turbofan", "iterations": 5, "warmup": 0},
            "engines": [{"id": name, "name": name, "type": "engine", "clocks": ["Date.now"]}
                        for name in ["r8", "v8_turbofan"]],
            "benchmarks": [{"id": name, "name": name, "category": "test"} for name in cases],
            "results": cases,
            "startup": {name: {"samples": [5], "stats": {"mean": 5, "median": 5, "std_dev": 0},
                              "error": None} for name in ["r8", "v8_turbofan"]},
        }
        script = r'''
const assert = require("node:assert/strict");
const fs = require("node:fs");
const vm = require("node:vm");
const data = JSON.parse(fs.readFileSync(0, "utf8"));
const source = fs.readFileSync(process.argv[1], "utf8");
const script = [...source.matchAll(/<script>([\s\S]*?)<\/script>/g)][0][1]
    .replace("/*BENCHMARK_DATA_PLACEHOLDER*/", JSON.stringify(data));
class Element {
    constructor(id = "") {
        this.id = id; this.children = []; this.events = {}; this.dataset = {};
        this.style = { setProperty() {} };
        this.classList = { add() {}, remove() {} }; this.html = "";
    }
    set innerHTML(value) { this.html = value; this.children = []; }
    get innerHTML() { return this.html; }
    appendChild(child) { this.children.push(child); }
    addEventListener(event, callback) { this.events[event] = callback; }
    querySelectorAll() { return this.children; }
    querySelector() { return this.children[0]; }
}
const elements = new Map();
const get = id => { if (!elements.has(id)) elements.set(id, new Element(id)); return elements.get(id); };
const matrix = new Element(), flat = new Element();
matrix.dataset.view = "matrix"; flat.dataset.view = "flat";
let ready;
const document = {
    getElementById: get,
    createElement: () => new Element(),
    addEventListener: (_event, callback) => ready = callback,
    querySelectorAll: selector => selector === "#view-mode .btn-toggle" ? [matrix, flat] : [],
};
const charts = {};
class Chart {
    constructor(element, options) {
        this.data = options.data; this.options = options.options; charts[element.id] = this;
    }
    update() {}
}
vm.runInNewContext(script, { document, Chart, console });
ready();
assert.match(get("iterations-meta").textContent, /0 Fresh-process Warmups/);
assert.ok(get("startup-tbody").children.some(row => row.innerHTML.includes("Date.now")));
function checkCharts(baseline) {
    for (const engine of data.engines) {
        const dataset = charts.speedupChart.data.datasets.find(set => set.label === engine.name);
        data.benchmarks.forEach((bench, index) => {
            const expected = data.results[bench.id][engine.id]?.comparisons[baseline]?.speedup ?? null;
            assert.equal(dataset.data[index], expected, engine.id + "/" + bench.id);
        });
    }
}
checkCharts("v8_turbofan");
const matrixText = get("matrix-tbody").children.map(row => row.innerHTML).join("\n");
assert.ok(matrixText.includes("server supplied label"));
assert.ok(matrixText.includes("below timer resolution"));
assert.ok(matrixText.includes("UNVERIFIED"));
assert.ok(!matrixText.includes("Infinity"));
assert.ok(!matrixText.includes("NaN"));
flat.events.click();
function checkFlat(baseline) {
    const rendered = get("summary-tbody").children.map(row => row.innerHTML).join("\n");
    for (const rows of Object.values(data.results)) {
        for (const row of Object.values(rows)) assert.ok(rendered.includes(row.comparisons[baseline].label));
    }
    assert.ok(!rendered.includes("Infinity"));
    assert.ok(!rendered.includes("NaN"));
}
checkFlat("v8_turbofan");
get("baseline-select").events.change({ target: { value: "r8" } });
checkCharts("r8");
checkFlat("r8");
const passed = Object.values(data.results).flatMap(Object.values)
    .filter(row => !row.error && row.checksum_status === "PASS").length;
assert.equal(get("card-parity").textContent,
    ((passed / (data.engines.length * data.benchmarks.length)) * 100).toFixed(0) + "% PASS");
console.log("HTML charts, matrix, flat view, parity and baseline switching passed");
'''
        proc = subprocess.run(
            ["node", "-e", script, str(runner.TEMPLATES_DIR / "report_template.html")],
            input=json.dumps(data), text=True, capture_output=True, timeout=15)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("baseline switching passed", proc.stdout)


if __name__ == "__main__":
    unittest.main()
