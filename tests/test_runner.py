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
                    Path("/Users/bassam/.paseo/worktrees/1jvariur/audit-benchmark-accuracy/.scratch/audit-fixture.js"))
        self.assertEqual(launch.call_args.args[0],
                         ["fake-node", "--jitless", "/Users/bassam/.paseo/worktrees/1jvariur/audit-benchmark-accuracy/.scratch/audit-fixture.js"])
        self.assertEqual(launch.call_args.kwargs["timeout"], 30)
        return result

    def test_valid_output_keeps_script_and_wall_times_separate(self):
        result = self.run_output('noise\nBENCHMARK_OUTPUT:{"duration_ms":2,"checksum":42}')
        self.assertTrue(result["success"])
        self.assertEqual(result["duration_ms"], 2)
        self.assertAlmostEqual(result["wall_duration_ms"], 5)
        self.assertEqual(result["checksum"], 42)
        self.assertEqual(result["clock"], "unknown")

    def test_timer_metadata_is_retained(self):
        for clock in ["performance.now", "Date.now"]:
            with self.subTest(clock=clock):
                result = self.run_output(runner.PREFIX + json.dumps(
                    {"duration_ms": 2, "checksum": 42, "clock": clock}))
                self.assertEqual(result["clock"], clock)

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
                {"command": "fake-node"}, Path("/Users/bassam/.paseo/worktrees/1jvariur/audit-benchmark-accuracy/.scratch/audit-fixture.js"))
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
                 checksum=42, warmup=0, target_checksum=None, expected=42, iterations=1,
                 target_checksums=None, target_failure=False):
        engines = [
            {"id": "r8", "name": "R8", "command": "fake-r8", "enabled": True},
            {"id": "v8_turbofan", "name": "Node", "command": "fake-node", "enabled": True},
        ]
        remaining = iter(target_checksums) if target_checksums is not None else None
        def sample(engine, script):
            if target_failure and engine["id"] == "r8":
                return {"success": False, "checksum": None, "error": "target failure"}
            if failed_baseline and engine["id"] == "v8_turbofan":
                return {"success": False, "error": "fixture failure"}
            value = target_mean if engine["id"] == "r8" else baseline_mean
            return {"success": True, "duration_ms": value, "wall_duration_ms": value + 5,
                    "clock": "Date.now",
                    "checksum": (next(remaining) if engine["id"] == "r8" and remaining is not None
                                 else target_checksum if engine["id"] == "r8" and target_checksum is not None
                                 else checksum), "error": None}
        files = {}
        def open_output(path, mode="r", **kwargs):
            self.assertEqual(mode, "w")
            stream = io.StringIO()
            files[Path(path).name] = stream
            return contextlib.nullcontext(stream)
        argv = ["runner.py", "--iterations", str(iterations), "--warmup", str(warmup),
                "--no-html", "--output-dir", "/Users/bassam/.paseo/worktrees/1jvariur/audit-benchmark-accuracy/.scratch/audit-output"]
        stdout = io.StringIO()
        with contextlib.ExitStack() as stack:
            stack.enter_context(patch.object(sys, "argv", argv))
            stack.enter_context(patch.object(runner, "measure_startup", return_value={
                "samples": [5], "stats": runner.calculate_stats([5]), "error": None,
                "successful_iterations": 1, "failed_iterations": 0}))
            stack.enter_context(patch.object(runner, "load_engine_registry", return_value=engines))
            stack.enter_context(patch.object(runner, "load_expected_checksums",
                                             return_value={"audit-fixture": expected} if expected is not None else {}))
            stack.enter_context(patch.object(runner, "discover_benchmarks",
                                             return_value=[Path("/Users/bassam/.paseo/worktrees/1jvariur/audit-benchmark-accuracy/.scratch/audit-fixture.js")]))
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
        self.assertEqual(result["comparisons"]["v8_turbofan"]["label"], "2.00x slower")
        self.assertEqual(result["clock"], "Date.now")
        self.assertEqual(result["clocks"], ["Date.now"])
        self.assertEqual(data["engines"][0]["clocks"], ["Date.now"])
        self.assertEqual(calls, 2)
        self.assertEqual(data["startup"]["r8"]["samples"], [5])
        self.assertIn("## Empty-script whole-process wall time", md)

    def test_faster_ratio(self):
        self.assertIn("2.00x faster", self.run_main(target_mean=1)[0])

    def test_checksum_mismatch_suppresses_ratio(self):
        md, data, _ = self.run_main(target_checksum=99)
        self.assertIn("MISMATCH", md)
        self.assertNotIn("x slower", md)
        self.assertEqual(data["results"]["audit-fixture"]["r8"]["checksum_status"], "MISMATCH")

    def test_zero_baseline_does_not_substitute_target(self):
        md, data, _ = self.run_main(baseline_mean=0, checksum=0, expected=0)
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

    def test_every_iteration_is_validated_and_retained(self):
        md, data, _ = self.run_main(iterations=2, target_checksums=[99, 42])
        result = data["results"]["audit-fixture"]["r8"]
        self.assertEqual(result["checksums"], [99, 42])
        self.assertEqual(len(result["measurements"]), 2)
        self.assertEqual(result["checksum_status"], "MISMATCH")
        self.assertNotIn("x slower", md)

    def test_agreeing_wrong_engines_do_not_pass(self):
        _, data, _ = self.run_main(checksum=99)
        self.assertTrue(all(r["checksum_status"] == "MISMATCH"
                            for r in data["results"]["audit-fixture"].values()))

    def test_missing_expected_is_unverified(self):
        _, data, _ = self.run_main(expected=None)
        self.assertEqual(data["results"]["audit-fixture"]["r8"]["checksum_status"], "UNVERIFIED")

    def test_failed_iterations_are_retained(self):
        _, data, _ = self.run_main(target_failure=True)
        result = data["results"]["audit-fixture"]["r8"]
        self.assertEqual(result["checksums"], [None])
        self.assertEqual(result["failed_iterations"], 1)
        self.assertEqual(result["checksum_status"], "FAIL")

    def test_invalid_iteration_arguments_stop_before_writes(self):
        for args in [["--iterations", "0"], ["--iterations", "-1"], ["--warmup", "-1"]]:
            with self.subTest(args=args), patch.object(sys, "argv", ["runner.py", *args]):
                with contextlib.redirect_stderr(io.StringIO()):
                    with self.assertRaises(SystemExit) as exc:
                        runner.main()
            self.assertEqual(exc.exception.code, 2)



class ExpectedChecksTests(unittest.TestCase):
    def test_frozen_answers_do_not_depend_on_baseline(self):
        self.assertEqual(runner.checksum_status([42, 42], 42, 2), "PASS")
        self.assertEqual(runner.checksum_status([99, 42], 42, 2), "MISMATCH")
        self.assertEqual(runner.checksum_status([True], 1, 1), "MISMATCH")
        self.assertEqual(runner.checksum_status([], 42, 0, failed=True), "FAIL")

    def test_expected_manifest_loads_zero_without_fallback(self):
        from unittest.mock import mock_open
        with patch("builtins.open", mock_open(read_data='{"benchmarks":{"zero":{"checksum":0}}}')):
            self.assertEqual(runner.load_expected_checksums(), {"zero": 0})

    def test_expected_manifest_rejects_nonfinite_values(self):
        from unittest.mock import mock_open
        with patch("builtins.open", mock_open(read_data='{"benchmarks":{"bad":{"checksum":NaN}}}')):
            with self.assertRaises(ValueError):
                runner.load_expected_checksums()


class StartupTests(unittest.TestCase):
    def test_separate_samples_use_identical_flags_and_no_checksum_protocol(self):
        proc = subprocess.CompletedProcess([], 0, "", "")
        with patch.object(runner.subprocess, "run", return_value=proc) as launch:
            with patch.object(runner.time, "perf_counter",
                              side_effect=[0, .005, 1, 1.007, 2, 2.009]):
                result = runner.measure_startup(
                    {"command": "fake-node", "args": ["--jitless", "{file}"]}, 2, 1)
        self.assertEqual(launch.call_count, 3)
        self.assertEqual(launch.call_args.args[0],
                         ["fake-node", "--jitless", str((runner.BENCHMARKS_DIR / "empty.js").resolve())])
        self.assertEqual(len(result["warmup_results"]), 1)
        self.assertEqual(len(result["samples"]), 2)
        self.assertAlmostEqual(result["stats"]["mean"], 8)
        self.assertIsNone(result["error"])

    def test_failed_startup_is_not_a_zero_time_success(self):
        with patch.object(runner.subprocess, "run",
                          return_value=subprocess.CompletedProcess([], 1, "", "startup failure")):
            result = runner.measure_startup({"command": "fake-node"}, 1, 0)
        self.assertEqual(result["samples"], [])
        self.assertEqual(result["failed_iterations"], 1)
        self.assertEqual(result["error"], "startup failure")

    def test_timeout_is_retained(self):
        with patch.object(runner.subprocess, "run",
                          side_effect=subprocess.TimeoutExpired("fake-node", 30)):
            result = runner.measure_startup({"command": "fake-node"}, 1, 0)
        self.assertEqual(result["error"], "Timeout after 30s")

    def test_empty_fixture_is_not_discovered_as_a_benchmark(self):
        with patch.object(Path, "exists", return_value=True):
            with patch.object(Path, "glob",
                              return_value=[Path("empty.js"), Path("01_arithmetic_loop.js")]):
                self.assertEqual(runner.discover_benchmarks(), [Path("01_arithmetic_loop.js")])


class ComparisonTests(unittest.TestCase):
    def test_ratios_require_verified_results_and_positive_finite_times(self):
        valid = {"mean": 2, "checksum_status": "PASS", "error": None}
        self.assertEqual(runner.validated_comparison(valid, valid, True)["speedup"], 1)
        for mean in [0, None, math.nan, math.inf]:
            with self.subTest(mean=mean):
                comparison = runner.validated_comparison({**valid, "mean": mean}, valid)
                self.assertIsNone(comparison["speedup"])
        self.assertIsNone(runner.validated_comparison(valid, None)["speedup"])
        self.assertIsNone(runner.validated_comparison(
            valid, {**valid, "checksum_status": "MISMATCH"})["speedup"])
        self.assertIsNone(runner.validated_comparison(
            {**valid, "error": "failed"}, valid)["speedup"])

if __name__ == "__main__":
    unittest.main()
