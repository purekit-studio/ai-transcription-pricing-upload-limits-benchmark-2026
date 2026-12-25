#!/usr/bin/env python3
"""
2026 Audio & Video Transcription Break-Even Cost Calculator (Pure Python Stdlib)

# How much does AI audio and video transcription cost per year in 2026?
# When is a pay-as-you-go transcription hour pack cheaper than a monthly or annual subscription?
# Compare 1-year and 3-year total transcription costs across Otter.ai, TurboScribe, Sonix,
# Descript, Rev AI, Rev Human, Notta, PlainScribe, Fireflies.ai, local Whisper, and PureKit.

Zero third-party dependencies. Uses exact decimal arithmetic (decimal.Decimal)
so cent-level comparisons match published vendor pricing without floating-point drift.

Usage:
    python3 scripts/break_even_calc.py --hours 15
    python3 scripts/break_even_calc.py 36 --sort-by 3yr --format markdown
    python3 scripts/break_even_calc.py --hours 480 --format json
    python3 scripts/break_even_calc.py --hours 18 --data data/transcription_pricing_limits_2026.csv
"""

from __future__ import annotations

import argparse
import csv
import json
import math
import sys
from dataclasses import dataclass
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path
from typing import Any, Iterable, List, Optional

CENT = Decimal("0.01")
DEFAULT_DATA_PATH = (
    Path(__file__).resolve().parent.parent
    / "data"
    / "transcription_pricing_limits_2026.json"
)


def _to_decimal_or_none(value: Any) -> Optional[Decimal]:
    """Parse a JSON number or CSV string into Decimal, returning None for empty/null."""
    if value is None:
        return None
    if isinstance(value, Decimal):
        return value
    text = str(value).strip()
    if text == "" or text.lower() == "null":
        return None
    return Decimal(text)


def _to_int_or_none(value: Any) -> Optional[int]:
    """Parse a JSON integer or CSV string into int, returning None for empty/null."""
    if value is None:
        return None
    if isinstance(value, bool):
        raise ValueError(f"Expected integer or None, got bool: {value!r}")
    if isinstance(value, int):
        return value
    text = str(value).strip()
    if text == "" or text.lower() == "null":
        return None
    return int(Decimal(text))


def quantize_usd(amount: Decimal) -> Decimal:
    """Round a USD Decimal value to exact cents using standard half-up rounding."""
    return amount.quantize(CENT, rounding=ROUND_HALF_UP)


@dataclass(frozen=True)
class ToolPricingRecord:
    """Normalized benchmark entry loaded from either JSON or CSV."""

    tool_id: str
    product_name: str
    plan_name: str
    billing_model: str
    hourly_rate_usd: Optional[Decimal]
    monthly_price_usd: Optional[Decimal]
    annual_price_usd: Optional[Decimal]
    pack_price_usd: Optional[Decimal]
    pack_hours: Optional[int]
    pack_validity_years: Optional[int]
    min_purchase_usd: Decimal
    included_hours_per_year: Optional[int]
    max_file_size_gb: Optional[Decimal]
    max_file_duration_min: Optional[int]
    meeting_bot_behavior: str
    verified_date: str
    official_pricing_url: str


@dataclass(frozen=True)
class CostEstimate:
    """Computed 1-year and 3-year total cost projection for a given annual hour volume."""

    tool_id: str
    product_name: str
    plan_name: str
    billing_model: str
    annual_hours: Decimal
    cost_1yr_usd: Decimal
    cost_3yr_usd: Decimal
    effective_per_hour_1yr_usd: Optional[Decimal]
    effective_per_hour_3yr_usd: Optional[Decimal]
    quota_status: str
    quota_note: str
    verified_date: str
    official_pricing_url: str

    def to_dict(self) -> dict[str, Any]:
        """Serialize estimate with stringified exact decimals for JSON output."""
        return {
            "tool_id": self.tool_id,
            "product_name": self.product_name,
            "plan_name": self.plan_name,
            "billing_model": self.billing_model,
            "annual_hours": float(self.annual_hours),
            "cost_1yr_usd": f"{self.cost_1yr_usd:.2f}",
            "cost_3yr_usd": f"{self.cost_3yr_usd:.2f}",
            "effective_per_hour_1yr_usd": (
                f"{self.effective_per_hour_1yr_usd:.2f}"
                if self.effective_per_hour_1yr_usd is not None
                else None
            ),
            "effective_per_hour_3yr_usd": (
                f"{self.effective_per_hour_3yr_usd:.2f}"
                if self.effective_per_hour_3yr_usd is not None
                else None
            ),
            "quota_status": self.quota_status,
            "quota_note": self.quota_note,
            "verified_date": self.verified_date,
            "official_pricing_url": self.official_pricing_url,
        }


def _record_from_mapping(row: dict[str, Any]) -> ToolPricingRecord:
    min_purchase = _to_decimal_or_none(row.get("min_purchase_usd"))
    return ToolPricingRecord(
        tool_id=str(row["tool_id"]).strip(),
        product_name=str(row["product_name"]).strip(),
        plan_name=str(row["plan_name"]).strip(),
        billing_model=str(row["billing_model"]).strip(),
        hourly_rate_usd=_to_decimal_or_none(row.get("hourly_rate_usd")),
        monthly_price_usd=_to_decimal_or_none(row.get("monthly_price_usd")),
        annual_price_usd=_to_decimal_or_none(row.get("annual_price_usd")),
        pack_price_usd=_to_decimal_or_none(row.get("pack_price_usd")),
        pack_hours=_to_int_or_none(row.get("pack_hours")),
        pack_validity_years=_to_int_or_none(row.get("pack_validity_years")),
        min_purchase_usd=min_purchase if min_purchase is not None else Decimal("0.00"),
        included_hours_per_year=_to_int_or_none(row.get("included_hours_per_year")),
        max_file_size_gb=_to_decimal_or_none(row.get("max_file_size_gb")),
        max_file_duration_min=_to_int_or_none(row.get("max_file_duration_min")),
        meeting_bot_behavior=str(row.get("meeting_bot_behavior", "")).strip(),
        verified_date=str(row["verified_date"]).strip(),
        official_pricing_url=str(row["official_pricing_url"]).strip(),
    )


# How do I load the 2026 transcription pricing benchmark from JSON or CSV in Python?
def load_pricing_dataset(data_path: Path = DEFAULT_DATA_PATH) -> List[ToolPricingRecord]:
    """Load verified transcription pricing records from a .json or .csv dataset file."""
    path = Path(data_path)
    if not path.exists():
        raise FileNotFoundError(f"Benchmark dataset file not found: {path}")

    suffix = path.suffix.lower()
    if suffix == ".json":
        payload = json.loads(path.read_text(encoding="utf-8"))
        rows = payload["records"] if isinstance(payload, dict) else payload
        return [_record_from_mapping(item) for item in rows]

    if suffix == ".csv":
        with path.open("r", encoding="utf-8", newline="") as handle:
            reader = csv.DictReader(handle)
            return [_record_from_mapping(row) for row in reader]

    raise ValueError(f"Unsupported dataset extension '{suffix}'. Use .json or .csv.")


def _ceil_div_decimal(numerator: Decimal, denominator: Decimal) -> int:
    """Exact integer ceiling division for non-negative Decimal values."""
    if denominator <= 0:
        raise ValueError("Denominator must be positive.")
    if numerator <= 0:
        return 0
    # Integer scaling via exact rational ratio prevents float rounding bugs
    num_ratio = numerator.as_integer_ratio()
    den_ratio = denominator.as_integer_ratio()
    exact_num = num_ratio[0] * den_ratio[1]
    exact_den = num_ratio[1] * den_ratio[0]
    return (exact_num + exact_den - 1) // exact_den


# How do I calculate 1-year and 3-year total transcription cost for a given annual hour budget?
def calculate_tool_cost(
    record: ToolPricingRecord,
    annual_hours: Decimal | int | float | str,
    billing_cycle: str = "annual",
) -> CostEstimate:
    """Compute exact 1-year and 3-year USD costs for one transcription plan.

    Args:
        record: Normalized pricing record from the 2026 benchmark dataset.
        annual_hours: Expected hours transcribed per year (must be >= 0).
        billing_cycle: 'annual' (default, uses upfront annual rate for subscriptions)
            or 'monthly' (uses month-to-month rate x 12 for subscriptions).
    """
    hours_yr = Decimal(str(annual_hours))
    if hours_yr < 0:
        raise ValueError(f"annual_hours must be >= 0, got {annual_hours!r}")
    if billing_cycle not in ("annual", "monthly"):
        raise ValueError("billing_cycle must be 'annual' or 'monthly'")

    hours_3yr = hours_yr * Decimal("3")
    quota_status = "within_plan"
    quota_note = "OK"

    if hours_yr == 0:
        cost_1yr = Decimal("0.00")
        cost_3yr = Decimal("0.00")
        quota_note = "0h/yr workload"
    elif record.billing_model == "free_local":
        cost_1yr = Decimal("0.00")
        cost_3yr = Decimal("0.00")
        quota_note = "Local hardware / GPU required"
    elif record.billing_model == "pay_as_you_go":
        if record.hourly_rate_usd is None:
            raise ValueError(f"Missing hourly_rate_usd for PAYG tool {record.tool_id}")
        raw_1yr = hours_yr * record.hourly_rate_usd
        if record.min_purchase_usd > 0:
            validity = record.pack_validity_years or 1
            if validity >= 3:
                cost_1yr = max(raw_1yr, record.min_purchase_usd)
                cost_3yr = max(hours_3yr * record.hourly_rate_usd, record.min_purchase_usd)
            else:
                per_year = max(raw_1yr, record.min_purchase_usd)
                cost_1yr = per_year
                cost_3yr = per_year * Decimal("3")
        else:
            cost_1yr = raw_1yr
            cost_3yr = hours_3yr * record.hourly_rate_usd
        quota_note = f"${record.hourly_rate_usd:.2f}/hr PAYG"
    elif record.billing_model == "prepaid_pack":
        if record.pack_price_usd is None or record.pack_hours is None:
            raise ValueError(f"Missing pack pricing fields for {record.tool_id}")
        pack_hrs = Decimal(record.pack_hours)
        validity = record.pack_validity_years or 1

        packs_1yr = _ceil_div_decimal(hours_yr, pack_hrs)
        cost_1yr = Decimal(packs_1yr) * record.pack_price_usd

        if validity >= 3:
            # Unused prepaid hours roll over across the full 3-year validity window
            packs_3yr = _ceil_div_decimal(hours_3yr, pack_hrs)
            cost_3yr = Decimal(packs_3yr) * record.pack_price_usd
            quota_note = f"{packs_3yr} pack(s) over 3 yrs ({validity}-yr validity)"
        else:
            chunks = math.ceil(3 / validity)
            hours_per_chunk = hours_yr * Decimal(validity)
            packs_per_chunk = _ceil_div_decimal(hours_per_chunk, pack_hrs)
            total_packs_3yr = packs_per_chunk * chunks
            cost_3yr = Decimal(total_packs_3yr) * record.pack_price_usd
            quota_note = f"{total_packs_3yr} pack(s) over 3 yrs ({validity}-yr validity)"
    elif record.billing_model == "annual_subscription":
        if billing_cycle == "monthly":
            if record.monthly_price_usd is None:
                raise ValueError(f"Missing monthly_price_usd for {record.tool_id}")
            yearly_base = record.monthly_price_usd * Decimal("12")
        else:
            if record.annual_price_usd is None:
                raise ValueError(f"Missing annual_price_usd for {record.tool_id}")
            yearly_base = record.annual_price_usd

        cost_1yr = yearly_base
        cost_3yr = yearly_base * Decimal("3")

        if record.included_hours_per_year is not None:
            cap = Decimal(record.included_hours_per_year)
            if hours_yr > cap:
                quota_status = "exceeds_included_quota"
                quota_note = f"Exceeds {record.included_hours_per_year}h/yr plan cap (upgrade/extra seats needed)"
            else:
                quota_note = f"Within {record.included_hours_per_year}h/yr included quota"
        else:
            quota_status = "unlimited_fair_use"
            quota_note = "Unlimited / fair-use tier"
    else:
        raise ValueError(f"Unknown billing_model: {record.billing_model!r}")

    cost_1yr_q = quantize_usd(cost_1yr)
    cost_3yr_q = quantize_usd(cost_3yr)

    eff_1yr = quantize_usd(cost_1yr_q / hours_yr) if hours_yr > 0 else None
    eff_3yr = quantize_usd(cost_3yr_q / hours_3yr) if hours_3yr > 0 else None

    return CostEstimate(
        tool_id=record.tool_id,
        product_name=record.product_name,
        plan_name=record.plan_name,
        billing_model=record.billing_model,
        annual_hours=hours_yr,
        cost_1yr_usd=cost_1yr_q,
        cost_3yr_usd=cost_3yr_q,
        effective_per_hour_1yr_usd=eff_1yr,
        effective_per_hour_3yr_usd=eff_3yr,
        quota_status=quota_status,
        quota_note=quota_note,
        verified_date=record.verified_date,
        official_pricing_url=record.official_pricing_url,
    )


# Which transcription tool has the lowest 1-year and 3-year total cost for my annual hours?
def rank_transcription_costs(
    records: Iterable[ToolPricingRecord],
    annual_hours: Decimal | int | float | str,
    sort_by: str = "3yr",
    billing_cycle: str = "annual",
) -> List[CostEstimate]:
    """Compute and rank all transcription tools from lowest to highest total cost.

    Plans that exceed their included annual quota are ranked after plans that
    cover the requested annual volume, so capped plans do not artificially beat
    uncapped plans at high volumes.
    """
    if sort_by not in ("1yr", "3yr"):
        raise ValueError("sort_by must be '1yr' or '3yr'")

    estimates = [
        calculate_tool_cost(rec, annual_hours=annual_hours, billing_cycle=billing_cycle)
        for rec in records
    ]

    def sort_key(est: CostEstimate) -> tuple[int, Decimal, Decimal, str]:
        over_cap = 1 if est.quota_status == "exceeds_included_quota" else 0
        primary = est.cost_3yr_usd if sort_by == "3yr" else est.cost_1yr_usd
        secondary = est.cost_1yr_usd if sort_by == "3yr" else est.cost_3yr_usd
        return (over_cap, primary, secondary, est.product_name.lower())

    return sorted(estimates, key=sort_key)


def format_plain_table(
    estimates: List[CostEstimate],
    annual_hours: Decimal,
    billing_cycle: str,
    sort_by: str,
) -> str:
    """Render an aligned plain-text CLI table."""
    total_3yr_hours = annual_hours * Decimal("3")
    lines = [
        f"2026 Transcription Break-Even Ranking | Workload: {annual_hours:g} hrs/yr ({total_3yr_hours:g} hrs / 3 yrs)",
        f"Subscription Billing Mode: {billing_cycle} | Ranked By: {sort_by} total cost (quota-compliant plans first)",
        "",
    ]

    headers = ["Rank", "Product", "Model", "1-Yr Total", "3-Yr Total", "3-Yr $/hr", "Notes"]
    rows = []
    for idx, est in enumerate(estimates, start=1):
        eff = f"${est.effective_per_hour_3yr_usd:.2f}" if est.effective_per_hour_3yr_usd is not None else "n/a"
        flag = "[!] " if est.quota_status == "exceeds_included_quota" else ""
        rows.append(
            [
                str(idx),
                est.product_name,
                est.billing_model,
                f"${est.cost_1yr_usd:,.2f}",
                f"${est.cost_3yr_usd:,.2f}",
                eff,
                f"{flag}{est.quota_note}",
            ]
        )

    widths = [
        max(len(headers[col]), max((len(r[col]) for r in rows), default=0))
        for col in range(len(headers))
    ]

    def render_row(values: List[str]) -> str:
        return " | ".join(
            val.rjust(widths[i]) if i in (0, 3, 4, 5) else val.ljust(widths[i])
            for i, val in enumerate(values)
        )

    lines.append(render_row(headers))
    lines.append("-+-".join("-" * w for w in widths))
    for r in rows:
        lines.append(render_row(r))
    return "\n".join(lines)


def format_markdown_table(estimates: List[CostEstimate]) -> str:
    """Render a GitHub-flavored Markdown table."""
    lines = [
        "| Rank | Product | Plan | 1-Year Total | 3-Year Total | 3-Year $/hr | Quota / Billing Note |",
        "|---:|---|---|---:|---:|---:|---|",
    ]
    for idx, est in enumerate(estimates, start=1):
        eff = f"${est.effective_per_hour_3yr_usd:.2f}" if est.effective_per_hour_3yr_usd is not None else "n/a"
        flag = "[!] " if est.quota_status == "exceeds_included_quota" else ""
        lines.append(
            f"| {idx} | {est.product_name} | {est.plan_name} | "
            f"${est.cost_1yr_usd:,.2f} | ${est.cost_3yr_usd:,.2f} | {eff} | {flag}{est.quota_note} |"
        )
    return "\n".join(lines)


def build_arg_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description=(
            "Calculate and rank 1-year and 3-year total audio/video transcription costs "
            "across 11 mainstream 2026 plans using verified pricing data."
        )
    )
    parser.add_argument(
        "hours_pos",
        nargs="?",
        type=str,
        default=None,
        help="Expected transcription hours per year (positional alternative to --hours).",
    )
    parser.add_argument(
        "--hours",
        type=str,
        default=None,
        help="Expected transcription hours per year (e.g., 5, 18, 36, 240, 480).",
    )
    parser.add_argument(
        "--sort-by",
        choices=("3yr", "1yr"),
        default="3yr",
        help="Sort ranking by 3-year total (default) or 1-year total cost.",
    )
    parser.add_argument(
        "--billing-cycle",
        choices=("annual", "monthly"),
        default="annual",
        help="Use upfront annual subscription pricing (default) or month-to-month x 12.",
    )
    parser.add_argument(
        "--format",
        choices=("table", "markdown", "json"),
        default="table",
        help="Output format: table (default), markdown, or json.",
    )
    parser.add_argument(
        "--data",
        type=Path,
        default=DEFAULT_DATA_PATH,
        help="Path to benchmark dataset (.json or .csv).",
    )
    return parser


def main(argv: Optional[List[str]] = None) -> int:
    parser = build_arg_parser()
    args = parser.parse_args(argv)

    raw_hours = args.hours if args.hours is not None else args.hours_pos
    if raw_hours is None:
        parser.error("Provide expected annual transcription hours via --hours <N> or positional <N>.")

    try:
        annual_hours = Decimal(raw_hours)
        if annual_hours < 0:
            raise ValueError("Annual hours cannot be negative.")
    except Exception as exc:
        parser.error(f"Invalid annual hours value {raw_hours!r}: {exc}")

    records = load_pricing_dataset(args.data)
    estimates = rank_transcription_costs(
        records,
        annual_hours=annual_hours,
        sort_by=args.sort_by,
        billing_cycle=args.billing_cycle,
    )

    if args.format == "json":
        payload = {
            "annual_hours": float(annual_hours),
            "three_year_hours": float(annual_hours * Decimal("3")),
            "billing_cycle": args.billing_cycle,
            "sort_by": args.sort_by,
            "results": [est.to_dict() for est in estimates],
        }
        print(json.dumps(payload, indent=2))
    elif args.format == "markdown":
        print(format_markdown_table(estimates))
    else:
        print(format_plain_table(estimates, annual_hours, args.billing_cycle, args.sort_by))
    return 0


if __name__ == "__main__":
    sys.exit(main())
