#!/usr/bin/env python3
"""Parsers for the live-image performance harness. No QEMU required."""

from __future__ import annotations

import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from measure import parse_analyze, parse_sample, percentile_summary


class ParseTests(unittest.TestCase):
    def test_guest_sample_and_startup_line(self) -> None:
        text = "\n".join(
            [
                "noise before the sample",
                "ANVEX_PERF cpu_total=1000 cpu_idle=800 cpu_iowait=50",
                "ANVEX_PERF kernel=7.3.7-arch1-1",
                "ANVEX_PERF virt=kvm",
                "ANVEX_PERF mem_MemTotal=2048000",
                "ANVEX_PERF mem_MemAvailable=1700000",
                "ANVEX_PERF analyze Startup finished in 1.594s (kernel) + 9.216s (userspace) = 10.810s",
                "ANVEX_PERF_DONE",
            ]
        )
        sample = parse_sample(text)
        self.assertEqual(sample["cpu_total"], "1000")
        self.assertEqual(sample["kernel"], "7.3.7-arch1-1")
        parsed = parse_analyze(sample["analyze"])
        self.assertEqual(parsed["kernel"], 1.594)
        self.assertEqual(parsed["userspace"], 9.216)
        self.assertEqual(parsed["total"], 10.810)

    def test_millisecond_startup_line(self) -> None:
        parsed = parse_analyze(["Startup finished in 400ms (kernel) + 800ms (userspace) = 1.200s"])
        self.assertEqual(parsed["kernel"], 0.4)
        self.assertEqual(parsed["userspace"], 0.8)
        self.assertEqual(parsed["total"], 1.2)

    def test_percentile_summary_uses_the_middle_trial(self) -> None:
        summary = percentile_summary([3.0, 1.0, 2.0])
        self.assertEqual(summary, {"trials": 3, "min": 1.0, "median": 2.0, "max": 3.0})

    def test_published_uefi_result_has_the_required_summary(self) -> None:
        path = Path(__file__).resolve().parent / "results" / "2026-12-08-qemu-uefi.json"
        report = json.loads(path.read_text())
        self.assertEqual(report["firmware"], "uefi")
        self.assertEqual(report["settle_s"], 10)
        self.assertGreaterEqual(len(report["trials"]), 3)
        for key in ("host_to_ready_s", "cpu_busy_pct", "mem_used_kib", "userspace_s", "kernel_s"):
            summary = report["summary"][key]
            self.assertLessEqual(summary["min"], summary["median"])
            self.assertLessEqual(summary["median"], summary["max"])


if __name__ == "__main__":
    unittest.main()
