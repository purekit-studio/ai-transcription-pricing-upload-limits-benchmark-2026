---
license: mit
language:
- en
pretty_name: AI Transcription Pricing & Upload Limits Benchmark (2026)
size_categories:
- n<1K
tags:
- transcription
- speech-to-text
- pricing-benchmark
- upload-limits
- privacy-policies
- saas-pricing
- tabular
configs:
- config_name: default
  data_files:
  - split: train
    path: data/transcription_pricing_limits_2026.csv
---

# Dataset Card for AI Transcription Pricing & Upload Limits Benchmark (2026)

## Dataset Summary

**AI Transcription Pricing & Upload Limits Benchmark (2026)** is an open, MIT-licensed tabular dataset capturing verified December 2026 (`2026-12-25`) pricing, billing models, single-file size/duration limits, live meeting bot behaviors, data deletion policies, and AI training stances across **11 mainstream audio and video transcription products**:

1. Whisper (Local / CLI)
2. PureKit
3. PlainScribe
4. Sonix
5. Rev AI
6. Rev Human
7. Notta
8. Otter.ai
9. TurboScribe
10. Fireflies.ai
11. Descript

The dataset is distributed in synchronized CSV (`data/transcription_pricing_limits_2026.csv`) and JSON (`data/transcription_pricing_limits_2026.json`) formats together with a zero-dependency Python standard library break-even calculator (`scripts/break_even_calc.py`) and unit test suite (`tests/test_break_even_calc.py`).

## Supported Uses

- **Total Cost of Ownership (TCO) & Break-Even Modeling**: Comparing 1-year and 3-year transcription costs across free local tools, pay-as-you-go per-hour services, prepaid hour packs, and recurring monthly/annual subscriptions.
- **Upload & Privacy Feature Audits**: Filtering transcription providers by multi-gigabyte video limits (`1 GB` to `16 GB` or `4 GB+` browser-local extraction), live meeting bot absence, automatic deletion windows, and AI training policies.
- **Reproducible Reference Tables & Research Citations**: Providing a dated, source-linked baseline (`verified_date = 2026-12-25`) for software procurement reviews, journalism/podcast workflow guides, and open-data repositories.

## Dataset Structure

### Data Files

- `data/transcription_pricing_limits_2026.csv`: Flat RFC-4180 UTF-8 CSV table (11 rows, 22 columns).
- `data/transcription_pricing_limits_2026.json`: Structured JSON object containing dataset-level metadata (`schema_version`, `dataset_name`, `verified_date`, `currency`, `maintainer`, `license`, `neutrality_notice`) and an 11-element `records` array with exact field parity to the CSV.

### Data Fields

| Field | Type | Description |
|---|---|---|
| `tool_id` | `string` | Stable lowercase slug identifier (e.g., `otter-ai`, `turboscribe`, `whisper-local`, `purekit`). |
| `product_name` | `string` | Public product name. |
| `plan_name` | `string` | Entry paid (or local open-source) tier modeled in the primary numeric columns. |
| `billing_model` | `string` | Normalized enum: `free_local`, `prepaid_pack`, `pay_as_you_go`, or `annual_subscription`. |
| `hourly_rate_usd` | `float \| null` | Published USD rate per audio/video hour for PAYG, prepaid pack, or free local tiers. |
| `monthly_price_usd` | `float \| null` | Month-to-month USD subscription price without annual commitment. |
| `annual_price_usd` | `float \| null` | Total upfront annual USD subscription cost (12 months). |
| `pack_price_usd` | `float \| null` | One-time USD price per prepaid hour pack (if applicable). |
| `pack_hours` | `int \| null` | Included transcription hours per prepaid pack. |
| `pack_validity_years` | `int \| null` | Credit or pack validity horizon in years (subject to mandatory local consumer law where applicable). |
| `min_purchase_usd` | `float` | Minimum USD top-up or initial purchase threshold (`0.00` when none). |
| `included_hours_per_year` | `int \| null` | Annual included transcription hour ceiling for capped subscription tiers (`null` for unlimited/fair-use or metered PAYG). |
| `free_tier_summary` | `string` | Concise summary of free-tier allowances and key restrictions. |
| `max_file_size_gb` | `float \| null` | Published maximum single-file size in GB (for split audio/video limits such as Notta `1 GB audio / 10 GB video`, stores the max video GB with the exact split in `file_limit_notes`; `null` when hardware-bound locally). |
| `max_file_duration_min` | `int \| null` | Published maximum single-file or single-conversation duration in minutes (`null` when no fixed per-file duration cap exists, e.g., monthly-quota tools like Descript). |
| `file_limit_notes` | `string` | Nuanced upload, browser-local extraction, batching, and storage notes. |
| `meeting_bot_behavior` | `string` | Whether a live bot joins Zoom/Google Meet/Microsoft Teams calls by default, optionally, or never. |
| `data_deletion_policy` | `string` | Documented retention and automatic/manual deletion behavior. |
| `ai_training_policy` | `string` | Documented AI model training policy and notable compliance certifications/limits (e.g., SOC 2 Type II, HIPAA BAA scope). |
| `pricing_notes` | `string` | Higher tiers, monthly vs. annual 3-year totals, and verification notes. |
| `verified_date` | `string` | ISO-8601 verification date (`2026-12-25`). |
| `official_pricing_url` | `string` | Canonical HTTPS vendor pricing or open-source repository URL. |

### Data Splits

| Split | Number of Records |
|---|---|
| `train` (full benchmark table) | `11` |

## Dataset Creation

### Curation Rationale

Public software pricing pages mix monthly billing with upfront annual discounts, separate file size caps from duration caps, and scatter AI training disclosures across separate privacy policies. This dataset normalizes all 11 mainstream transcription options into one comparable schema so developers, journalists, researchers, and creators can run reproducible break-even calculations locally.

### Source Data & Verification Methodology

- Every record was compiled and live cross-checked on **`2026-12-25`** against published vendor pricing pages, official help centers, and privacy policies (including Rev's seat-subscription pivot to Essentials `$29.99/seat/mo` / `$305.90/yr` with legacy `$0.25/min` PAYG noted where available, Otter's `$99.96/yr` annual baseline and `5 GB` cap, Notta's `1 GB audio / 10 GB video` cap, Descript's `null` per-file duration cap separated from its `10h/mo` quota, and Sonix's all-tier default zero AI training policy plus `Pro $80/mo ($800/yr)` tier).
- Month-to-month rates are always separated from upfront annual rates.
- Where automated HTTP fetches encountered bot-protection blocks (`HTTP 403` on `turboscribe.ai/pricing` and `rev.com/pricing` on `2026-12-19` and `2026-12-25`), values were cross-checked against public search summaries and December 2026 manual pricing audits and explicitly flagged in `pricing_notes`.

## Considerations for Using the Data

### Limitations & Pricing Drift

- **Point-in-time snapshot**: SaaS pricing, free-tier quotas, upload caps, and privacy terms change without notice. Always check the linked `official_pricing_url` before making purchasing or legal compliance decisions.
- **Entry-tier normalization**: Numeric columns represent each vendor's entry paid tier (or free local baseline) for apples-to-apples break-even modeling; enterprise and multi-seat tiers are summarized in `pricing_notes`.
- **Not legal or compliance advice**: Privacy, HIPAA BAA, and SOC 2 Type II notes summarize public vendor documentation as of `2026-12-25` and do not constitute legal advice.

### Conflict-of-Interest Disclosure

This dataset is curated and maintained by **PureKit Studio**, operator of PureKit (`https://purekittools.com/`). PureKit is included strictly as one neutral row among 11 products using identical schema definitions and entry-tier cost formulas (`$9.99 / 20h`). The bundled calculator and documentation explicitly report workloads where offline local Whisper (`$0`), TurboScribe Unlimited (`$120/yr`), Sonix (zero AI training across all tiers; Enterprise SOC 2 reports & HIPAA BAA), or Rev Human (`$1.99/min`) are cheaper or better suited.

## Licensing Information

Released under the **MIT License** (`Copyright (c) 2026 PureKit Studio`). All third-party product names and trademarks belong to their respective owners and are cited purely for descriptive comparison.

## Citation & Archiving (Hugging Face Datasets & Zenodo)

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25631451.svg)](https://doi.org/10.5281/zenodo.25631451)

This dataset is permanently archived on **Zenodo** (Version 1.0.0 DOI: `10.5281/zenodo.25631451` · All-Versions Concept DOI: `10.5281/zenodo.25631450` · Record: https://zenodo.org/records/25631451). When publishing to **Hugging Face Datasets**, copy this file to the root of the HF dataset repository as `README.md` alongside the `data/` directory.

**APA**:
> PureKit Studio. (2026). *AI Transcription Pricing, Upload Limits, Retention & Privacy Benchmark Dataset (December 2026)* (Version 1.0.0) [Dataset]. Zenodo. https://doi.org/10.5281/zenodo.25631451

**BibTeX**:
```bibtex
@dataset{purekit_studio_2026_25631451,
  author       = {{PureKit Studio}},
  title        = {AI Transcription Pricing, Upload Limits, Retention & Privacy Benchmark Dataset (December 2026)},
  year         = {2026},
  month        = dec,
  version      = {1.0.0},
  publisher    = {Zenodo},
  license      = {MIT},
  doi          = {10.5281/zenodo.25631451},
  url          = {https://doi.org/10.5281/zenodo.25631451}
}
```
