"""Deterministic runner checks; no engine processes, downloads, or output files."""
import contextlib
import io
import json
import math
from pathlib import Path
import subprocess
import sys
import unittest
from unittest.mock import patch

import runner


class ProtocolTests(unittest.TestCase):
    def run_output(self, output, returncode=0, stderr=""):
        proc = subprocess.CompletedProcess([], returncode, output, stderr)
        with patch.object(runner.subprocess, "run", return_value=proc) as launch:
            with patch.object(runner.time, "perf_counter", side_effect=[10, 10.005]):
                result = runner.run_single_benchmark(
                    {"command": "fake-node", "args": ["--jitless", "{file}"]},
                    Path("/private/tmp/audit-fixture.js"))
        self.assertEqual(launch.call_args.args[0],
                         ["fake-node", "--jitless", "/private/tmp/audit-fixture.js"])
        self.assertEqual(launch.call_args.kwargs["timeout"], 30)
        return result

    def test_valid_output_keeps_script_and_wall_times_separate(self):
        result = self.run_output('noise\nBENCHMARK_OUTPUT:{"duration_ms":2,"checksum":42}')
        self.assertTrue(result["success"])
        self.assertEqual(result["duration_ms"], 2)
        self.assertAlmostEqual(result["wall_duration_ms"], 5)
        self.assertEqual(result["checksum"], 42)

    def test_zero_duration_and_zero_checksum_are_valid(self):
        result = self.run_output('BENCHMARK_OUTPUT:{"duration_ms":0,"checksum":0}')
        self.assertTrue(result["success"])
        self.assertEqual(result["duration_ms"], 0)
        self.assertEqual(result["checksum"], 0)

    def test_missing_output_is_failure(self):
        self.assertFalse(self.run_output("nonempty ordinary output")["success"])

    def test_malformed_output_is_failure(self):
        self.assertFalse(self.run_output("BENCHMARK_OUTPUT:{broken")["success"])

    def test_invalid_payloads_are_failures(self):
        for payload in [[], None, {}, {"checksum": 1},
                        {"duration_ms": 1}, {"duration_ms": 1, "checksum": None}]:
            with self.subTest(payload=payload):
                self.assertFalse(self.run_output(
                    runner.PREFIX + json.dumps(payload))["success"])

    def test_invalid_durations_are_failures(self):
        for duration in [-1, math.nan, math.inf, -math.inf, True, "2", None]:
            with self.subTest(duration=duration):
                self.assertFalse(self.run_output(runner.PREFIX + json.dumps(
                    {"duration_ms": duration, "checksum": 42}))["success"])

    def test_nonzero_exit_is_failure_even_with_valid_payload(self):
        result = self.run_output('BENCHMARK_OUTPUT:{"duration_ms":1,"checksum":42}',
                                 returncode=1, stderr="engine error")
        self.assertFalse(result["success"])
        self.assertEqual(result["error"], "engine error")

    def test_timeout_is_failure(self):
        with patch.object(runner.subprocess, "run",
                          side_effect=subprocess.TimeoutExpired("fake-node", 30)):
            result = runner.run_single_benchmark(
                {"command": "fake-node"}, Path("/private/tmp/audit-fixture.js"))
        self.assertFalse(result["success"])
        self.assertEqual(result["error"], "Timeout after 30s")


class StatisticsTests(unittest.TestCase):
    def test_known_mean_median_sample_stddev_and_extrema(self):
        stats = runner.calculate_stats([1, 2, 9])
        self.assertEqual(stats["mean"], 4)
        self.assertEqual(stats["median"], 2)
        self.assertAlmostEqual(stats["std_dev"], math.sqrt(19))
        self.assertEqual((stats["min"], stats["max"]), (1, 9))

    def test_singleton_stddev(self):
        self.assertEqual(runner.calculate_stats([4])["std_dev"], 0)

    def test_even_median(self):
        self.assertEqual(runner.calculate_stats([9, 1, 7, 3])["median"], 5)


class SummaryTests(unittest.TestCase):
    def run_main(self, target_mean=4, baseline_mean=2, failed_baseline=False,
                 checksum=42, warmup=0, target_checksum=None):
        engines = [
            {"id": "r8", "name": "R8", "command": "fake-r8", "enabled": True},
            {"id": "v8_turbofan", "name": "Node", "command": "fake-node", "enabled": True},
        ]
        def sample(engine, script):
            if failed_baseline and engine["id"] == "v8_turbofan":
                return {"success": False, "error": "fixture failure"}
            value = target_mean if engine["id"] == "r8" else baseline_mean
            return {"success": True, "duration_ms": value, "wall_duration_ms": value + 5,
                    "checksum": (target_checksum if engine["id"] == "r8" and target_checksum is not None
                                 else checksum), "error": None}
        files = {}
        def open_output(path, mode="r", **kwargs):
            self.assertEqual(mode, "w")
            stream = io.StringIO()
            files[Path(path).name] = stream
            return contextlib.nullcontext(stream)
        argv = ["runner.py", "--iterations", "1", "--warmup", str(warmup),
                "--no-html", "--output-dir", "/private/tmp/audit-output"]
        stdout = io.StringIO()
        with contextlib.ExitStack() as stack:
            stack.enter_context(patch.object(sys, "argv", argv))
            stack.enter_context(patch.object(runner, "load_engine_registry", return_value=engines))
            stack.enter_context(patch.object(runner, "discover_benchmarks",
                                             return_value=[Path("/private/tmp/audit-fixture.js")]))
            stack.enter_context(patch.object(Path, "exists", return_value=False))
            stack.enter_context(patch.object(Path, "mkdir"))
            stack.enter_context(patch("builtins.open", side_effect=open_output))
            launches = stack.enter_context(patch.object(runner, "run_single_benchmark",
                                                        side_effect=sample))
            stack.enter_context(contextlib.redirect_stdout(stdout))
            runner.main()
        return files["summary.md"].getvalue(), json.loads(files["latest.json"].getvalue()), launches.call_count

    def test_ratio_direction_and_separate_wall_export(self):
        md, data, calls = self.run_main()
        self.assertIn("2.00x slower", md)
        self.assertIn("1.00x (Base)", md)
        result = data["results"]["audit-fixture"]["r8"]
        self.assertEqual(result["samples"], [4])
        self.assertEqual(result["wall_samples"], [9])
        self.assertEqual(result["wall_stats"]["mean"], 9)
        self.assertEqual(calls, 2)

    def test_faster_ratio(self):
        self.assertIn("2.00x faster", self.run_main(target_mean=1)[0])

    def test_checksum_mismatch_suppresses_ratio(self):
        md, data, _ = self.run_main(target_checksum=99)
        self.assertIn("MISMATCH", md)
        self.assertNotIn("x slower", md)
        self.assertEqual(data["results"]["audit-fixture"]["r8"]["checksum_status"], "MISMATCH")

    def test_zero_baseline_does_not_substitute_target(self):
        md, data, _ = self.run_main(baseline_mean=0, checksum=0)
        self.assertEqual(md.count("n/a (below timer resolution)"), 2)
        self.assertNotIn("1.00x (Base)", md)
        self.assertEqual(data["results"]["audit-fixture"]["r8"]["checksum_status"], "PASS")

    def test_zero_target_has_no_ratio(self):
        md, _, _ = self.run_main(target_mean=0)
        self.assertIn("n/a (below timer resolution)", md)

    def test_unavailable_baseline_has_no_ratio(self):
        md, _, _ = self.run_main(failed_baseline=True)
        self.assertIn("n/a (baseline unavailable)", md)
        self.assertNotIn("x faster", md)
        self.assertNotIn("x slower", md)

    def test_warmup_calls_are_separate_from_samples(self):
        _, data, calls = self.run_main(warmup=2)
        self.assertEqual(calls, 6)
        self.assertEqual(len(data["results"]["audit-fixture"]["r8"]["samples"]), 1)

    def test_invalid_iteration_arguments_stop_before_writes(self):
        for args in [["--iterations", "0"], ["--iterations", "-1"], ["--warmup", "-1"]]:
            with self.subTest(args=args), patch.object(sys, "argv", ["runner.py", *args]):
                with contextlib.redirect_stderr(io.StringIO()):
                    with self.assertRaises(SystemExit) as exc:
                        runner.main()
            self.assertEqual(exc.exception.code, 2)


if __name__ == "__main__":
    unittest.main()
