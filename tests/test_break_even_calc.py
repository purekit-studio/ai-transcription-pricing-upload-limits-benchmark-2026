#!/usr/bin/env python3
"""Unit tests verifying 2026 transcription dataset integrity and break-even arithmetic."""

from __future__ import annotations

import csv
import json
import subprocess
import sys
import unittest
from decimal import Decimal
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
DATA_JSON = REPO_ROOT / "data" / "transcription_pricing_limits_2026.json"
DATA_CSV = REPO_ROOT / "data" / "transcription_pricing_limits_2026.csv"
SCRIPT_PATH = REPO_ROOT / "scripts" / "break_even_calc.py"

sys.path.insert(0, str(REPO_ROOT / "scripts"))
import break_even_calc as calc  # noqa: E402


EXPECTED_TOOL_IDS = {
    "whisper-local",
    "purekit",
    "plainscribe",
    "sonix",
    "rev-ai",
    "rev-human",
    "notta",
    "otter-ai",
    "turboscribe",
    "fireflies-ai",
    "descript",
}


class DatasetIntegrityTests(unittest.TestCase):
    def test_csv_and_json_parse_and_match_exactly(self) -> None:
        json_records = calc.load_pricing_dataset(DATA_JSON)
        csv_records = calc.load_pricing_dataset(DATA_CSV)

        self.assertEqual(len(json_records), 11)
        self.assertEqual(len(csv_records), 11)
        self.assertEqual({r.tool_id for r in json_records}, EXPECTED_TOOL_IDS)
        self.assertEqual(json_records, csv_records)

    def test_all_rows_have_iso_date_and_https_url(self) -> None:
        raw_json = json.loads(DATA_JSON.read_text(encoding="utf-8"))
        self.assertEqual(raw_json["verified_date"], "2026-12-25")
        self.assertEqual(raw_json["license"], "MIT")
        self.assertEqual(raw_json["maintainer"], "PureKit Studio")

        with DATA_CSV.open("r", encoding="utf-8", newline="") as handle:
            csv_rows = list(csv.DictReader(handle))

        self.assertEqual(len(csv_rows), len(raw_json["records"]))
        for rec in raw_json["records"]:
            self.assertEqual(rec["verified_date"], "2026-12-25")
            self.assertTrue(
                rec["official_pricing_url"].startswith("https://"),
                f"Invalid URL for {rec['tool_id']}: {rec['official_pricing_url']}",
            )
            self.assertTrue(len(rec["data_deletion_policy"]) > 10)
            self.assertTrue(len(rec["ai_training_policy"]) > 10)
            self.assertTrue(len(rec["meeting_bot_behavior"]) > 4)

    def test_december_2026_vendor_factcheck_guardrails(self) -> None:
        """Guards key December 2026 verified vendor pricing and upload-limit invariants."""
        records = {r.tool_id: r for r in calc.load_pricing_dataset(DATA_JSON)}

        # 1. Descript Hobbyist: 10h/mo is monthly quota, not single-file duration cap
        self.assertIsNone(records["descript"].max_file_duration_min)
        self.assertEqual(records["descript"].included_hours_per_year, 120)

        # 2. Published single-file GB limits for Otter (5 GB) and Notta (10 GB video / 1 GB audio)
        self.assertEqual(records["otter-ai"].max_file_size_gb, Decimal("5.0"))
        self.assertEqual(records["notta"].max_file_size_gb, Decimal("10.0"))

        # 3. Unified Otter.ai Pro annual price ($8.33 x 12 = $99.96/yr)
        self.assertEqual(records["otter-ai"].annual_price_usd, Decimal("99.96"))

        # 4. Rev AI reflects Essentials seat subscription pivot ($29.99/mo, $305.90/yr, 1000h/yr)
        self.assertEqual(records["rev-ai"].billing_model, "annual_subscription")
        self.assertEqual(records["rev-ai"].monthly_price_usd, Decimal("29.99"))
        self.assertEqual(records["rev-ai"].annual_price_usd, Decimal("305.90"))
        self.assertEqual(records["rev-ai"].included_hours_per_year, 1000)

        # Sonix all-tier zero training + Pro $80/mo ($800/yr) verified in raw JSON
        raw_by_id = {
            r["tool_id"]: r
            for r in json.loads(DATA_JSON.read_text(encoding="utf-8"))["records"]
        }
        self.assertIn("first-party or third-party", raw_by_id["sonix"]["ai_training_policy"])
        self.assertIn("Pro $80/mo ($800/yr", raw_by_id["sonix"]["pricing_notes"])
        self.assertIn("legacy / a la carte", raw_by_id["rev-ai"]["pricing_notes"])
        self.assertIn("1 GB max audio / 10 GB max video", raw_by_id["notta"]["file_limit_notes"])


class BreakEvenArithmeticTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.records = calc.load_pricing_dataset(DATA_JSON)
        cls.by_id = {r.tool_id: r for r in cls.records}

    def test_zero_hours_workload(self) -> None:
        estimates = calc.rank_transcription_costs(self.records, annual_hours=0)
        for est in estimates:
            self.assertEqual(est.cost_1yr_usd, Decimal("0.00"))
            self.assertEqual(est.cost_3yr_usd, Decimal("0.00"))
            self.assertIsNone(est.effective_per_hour_1yr_usd)
            self.assertIsNone(est.effective_per_hour_3yr_usd)

    def test_negative_hours_rejected(self) -> None:
        with self.assertRaises(ValueError):
            calc.calculate_tool_cost(self.by_id["purekit"], annual_hours=-1)

    def test_occasional_5_hours_per_year_15_hours_over_3_years(self) -> None:
        """Matches 2026-12-25 verified occasional-user benchmark (5h/yr = 15h / 3 yrs)."""
        ranked = calc.rank_transcription_costs(self.records, annual_hours=5, sort_by="3yr")
        by_id = {e.tool_id: e for e in ranked}

        self.assertEqual(by_id["whisper-local"].cost_1yr_usd, Decimal("0.00"))
        self.assertEqual(by_id["whisper-local"].cost_3yr_usd, Decimal("0.00"))

        # PureKit Starter $9.99/20h rolls over across 3-year validity -> 1 pack covers 15h
        self.assertEqual(by_id["purekit"].cost_1yr_usd, Decimal("9.99"))
        self.assertEqual(by_id["purekit"].cost_3yr_usd, Decimal("9.99"))
        self.assertEqual(by_id["purekit"].effective_per_hour_3yr_usd, Decimal("0.67"))

        # PlainScribe $4/hr -> $20/yr -> $60/3yr
        self.assertEqual(by_id["plainscribe"].cost_1yr_usd, Decimal("20.00"))
        self.assertEqual(by_id["plainscribe"].cost_3yr_usd, Decimal("60.00"))

        # Sonix $10/hr -> $50/yr -> $150/3yr
        self.assertEqual(by_id["sonix"].cost_1yr_usd, Decimal("50.00"))
        self.assertEqual(by_id["sonix"].cost_3yr_usd, Decimal("150.00"))

        # Annual subscriptions (Otter unified at $99.96/yr; Rev AI Essentials at $305.90/yr)
        self.assertEqual(by_id["notta"].cost_3yr_usd, Decimal("293.97"))
        self.assertEqual(by_id["otter-ai"].cost_3yr_usd, Decimal("299.88"))
        self.assertEqual(by_id["turboscribe"].cost_3yr_usd, Decimal("360.00"))
        self.assertEqual(by_id["fireflies-ai"].cost_3yr_usd, Decimal("360.00"))
        self.assertEqual(by_id["descript"].cost_3yr_usd, Decimal("576.00"))
        self.assertEqual(by_id["rev-ai"].cost_1yr_usd, Decimal("305.90"))
        self.assertEqual(by_id["rev-ai"].cost_3yr_usd, Decimal("917.70"))

        # Rev Human $119.40/hr -> $597/yr -> $1,791/3yr
        self.assertEqual(by_id["rev-human"].cost_1yr_usd, Decimal("597.00"))
        self.assertEqual(by_id["rev-human"].cost_3yr_usd, Decimal("1791.00"))

        self.assertEqual(ranked[0].tool_id, "whisper-local")
        self.assertEqual(ranked[1].tool_id, "purekit")
        self.assertEqual(ranked[2].tool_id, "plainscribe")
        self.assertEqual(ranked[-1].tool_id, "rev-human")

    def test_plainscribe_minimum_topup_applies_below_2_5_hours(self) -> None:
        est = calc.calculate_tool_cost(self.by_id["plainscribe"], annual_hours=1)
        self.assertEqual(est.cost_1yr_usd, Decimal("10.00"))
        self.assertEqual(est.cost_3yr_usd, Decimal("30.00"))

    def test_biweekly_36_hours_per_year_108_hours_over_3_years(self) -> None:
        ranked = calc.rank_transcription_costs(self.records, annual_hours=36, sort_by="3yr")
        by_id = {e.tool_id: e for e in ranked}

        # 36h/yr -> 2 starter packs/yr ($19.98); 108h/3yrs -> ceil(108/20)=6 packs ($59.94)
        self.assertEqual(by_id["purekit"].cost_1yr_usd, Decimal("19.98"))
        self.assertEqual(by_id["purekit"].cost_3yr_usd, Decimal("59.94"))

        # Notta Pro Annual $97.99/yr ($293.97/3yr) beats PlainScribe ($432/3yr) at 36h/yr
        self.assertEqual(by_id["notta"].cost_3yr_usd, Decimal("293.97"))
        self.assertEqual(by_id["otter-ai"].cost_3yr_usd, Decimal("299.88"))
        self.assertEqual(by_id["plainscribe"].cost_3yr_usd, Decimal("432.00"))
        self.assertEqual(by_id["rev-ai"].cost_3yr_usd, Decimal("917.70"))
        self.assertEqual(by_id["sonix"].cost_3yr_usd, Decimal("1080.00"))

    def test_crossover_240_hours_per_year_and_high_volume_480_hours(self) -> None:
        # At 240h/yr: PureKit Starter is 12 packs = $119.88/yr vs TurboScribe $120.00/yr
        est_240_pk = calc.calculate_tool_cost(self.by_id["purekit"], annual_hours=240)
        est_240_ts = calc.calculate_tool_cost(self.by_id["turboscribe"], annual_hours=240)
        self.assertEqual(est_240_pk.cost_1yr_usd, Decimal("119.88"))
        self.assertEqual(est_240_ts.cost_1yr_usd, Decimal("120.00"))

        # At 480h/yr (40h/mo): TurboScribe Unlimited ($120/yr) beats PureKit Starter ($239.76/yr)
        ranked_480 = calc.rank_transcription_costs(self.records, annual_hours=480, sort_by="1yr")
        by_id = {e.tool_id: e for e in ranked_480}

        self.assertEqual(by_id["turboscribe"].cost_1yr_usd, Decimal("120.00"))
        self.assertEqual(by_id["purekit"].cost_1yr_usd, Decimal("239.76"))
        self.assertEqual(by_id["rev-ai"].cost_1yr_usd, Decimal("305.90"))
        self.assertEqual(by_id["rev-ai"].quota_status, "within_plan")
        self.assertLess(by_id["turboscribe"].cost_1yr_usd, by_id["purekit"].cost_1yr_usd)

        # Capped plans (Descript 120h, Otter 240h, Notta 360h) must be flagged as exceeding quota
        self.assertEqual(by_id["descript"].quota_status, "exceeds_included_quota")
        self.assertEqual(by_id["otter-ai"].quota_status, "exceeds_included_quota")
        self.assertEqual(by_id["notta"].quota_status, "exceeds_included_quota")

        # Quota-compliant top 3 at 480h/yr: Whisper ($0), Fireflies/TurboScribe ($120/yr)
        self.assertEqual(ranked_480[0].tool_id, "whisper-local")
        self.assertIn(ranked_480[1].tool_id, {"fireflies-ai", "turboscribe"})
        self.assertIn(ranked_480[2].tool_id, {"fireflies-ai", "turboscribe"})

    def test_monthly_billing_cycle_option(self) -> None:
        est_ts_mo = calc.calculate_tool_cost(
            self.by_id["turboscribe"], annual_hours=12, billing_cycle="monthly"
        )
        self.assertEqual(est_ts_mo.cost_1yr_usd, Decimal("240.00"))
        self.assertEqual(est_ts_mo.cost_3yr_usd, Decimal("720.00"))

        est_otter_mo = calc.calculate_tool_cost(
            self.by_id["otter-ai"], annual_hours=12, billing_cycle="monthly"
        )
        self.assertEqual(est_otter_mo.cost_1yr_usd, Decimal("203.88"))
        self.assertEqual(est_otter_mo.cost_3yr_usd, Decimal("611.64"))

        est_rev_mo = calc.calculate_tool_cost(
            self.by_id["rev-ai"], annual_hours=12, billing_cycle="monthly"
        )
        self.assertEqual(est_rev_mo.cost_1yr_usd, Decimal("359.88"))
        self.assertEqual(est_rev_mo.cost_3yr_usd, Decimal("1079.64"))


class CliExecutionTests(unittest.TestCase):
    def test_cli_json_and_csv_produce_identical_results(self) -> None:
        proc_json = subprocess.run(
            [sys.executable, str(SCRIPT_PATH), "--hours", "18", "--format", "json"],
            check=True,
            capture_output=True,
            text=True,
        )
        proc_csv = subprocess.run(
            [
                sys.executable,
                str(SCRIPT_PATH),
                "--hours",
                "18",
                "--format",
                "json",
                "--data",
                str(DATA_CSV),
            ],
            check=True,
            capture_output=True,
            text=True,
        )
        out_json = json.loads(proc_json.stdout)
        out_csv = json.loads(proc_csv.stdout)
        self.assertEqual(out_json, out_csv)
        self.assertEqual(len(out_json["results"]), 11)

    def test_cli_table_and_markdown_formats(self) -> None:
        for fmt in ("table", "markdown"):
            proc = subprocess.run(
                [sys.executable, str(SCRIPT_PATH), "36", "--format", fmt],
                check=True,
                capture_output=True,
                text=True,
            )
            self.assertIn("Whisper (Local / CLI)", proc.stdout)
            self.assertIn("TurboScribe", proc.stdout)
            self.assertIn("PureKit", proc.stdout)


if __name__ == "__main__":
    unittest.main()
