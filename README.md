# AI Transcription Pricing & Upload Limits Benchmark (2026)

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25631451.svg)](https://doi.org/10.5281/zenodo.25631451)
[![Hugging Face Dataset](https://img.shields.io/badge/Hugging%20Face-Dataset-ffd21e?logo=huggingface&logoColor=000)](https://huggingface.co/datasets/purekit-studio/ai-transcription-pricing-upload-limits-benchmark-2026)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](./LICENSE)
[![Data Verified](https://img.shields.io/badge/Data%20Verified-2026--12--25-2f6f4e.svg)](./data/transcription_pricing_limits_2026.csv)

Open MIT-licensed dataset and pure-Python break-even calculator comparing 11 audio and video transcription services verified on `2026-12-25`: **Whisper (Local / CLI)**, **PureKit**, **PlainScribe**, **Sonix**, **Rev AI**, **Rev Human**, **Notta**, **Otter.ai**, **TurboScribe**, **Fireflies.ai**, and **Descript**. Effective rates span **$0.00/hr** (offline local Whisper) to **$119.40/hr** (Rev Human), with entry annual subscriptions ranging from **$97.99/yr to $305.90/yr** and single-file upload limits spanning **1 GB to 16 GB** (or **4 GB+** via browser-local audio extraction).

Every figure is stored in machine-readable CSV (`data/transcription_pricing_limits_2026.csv`) and JSON (`data/transcription_pricing_limits_2026.json`) alongside a zero-dependency Python CLI (`scripts/break_even_calc.py`) that computes exact 1-year and 3-year total costs for any annual hour volume.

---

## Quick Start (Zero Dependencies, Python 3.9+)

Clone or download this repository and run the calculator directly with the Python standard library:

```bash
# 1. Occasional user (5 hours/year = 15 hours over 3 years)
python3 scripts/break_even_calc.py --hours 5

# 2. Bi-weekly podcaster or journalist (36 hours/year = 108 hours over 3 years)
python3 scripts/break_even_calc.py --hours 36 --format markdown

# 3. High-volume studio or agency (480 hours/year = 40 hours/month)
python3 scripts/break_even_calc.py --hours 480 --sort-by 1yr

# 4. Run against CSV instead of JSON, or compare month-to-month subscription billing
python3 scripts/break_even_calc.py --hours 18 --data data/transcription_pricing_limits_2026.csv
python3 scripts/break_even_calc.py --hours 18 --billing-cycle monthly --format json

# 5. Verify dataset schema parity and exact cent arithmetic
python3 -m unittest discover -s tests -v
```

> **Prefer a browser UI?** An interactive, zero-login web calculator powered by this same December 2026 benchmark dataset is available at [purekittools.com/tools/transcription-cost-calculator](https://purekittools.com/tools/transcription-cost-calculator).

---

## Repository Structure

| Path | Description |
|---|---|
| `data/transcription_pricing_limits_2026.csv` | Normalized 11-row CSV benchmark (22 columns: pricing, file/duration caps, bot behavior, deletion & AI training policies, verification date, official URLs). |
| `data/transcription_pricing_limits_2026.json` | Identical 11-row dataset wrapped with schema metadata (`schema_version`, `verified_date`, `currency`, `license`, `neutrality_notice`). |
| `scripts/break_even_calc.py` | Pure stdlib Python CLI calculator using `decimal.Decimal` for exact 1-year and 3-year total cost rankings (`table`, `markdown`, and `json` outputs). |
| `tests/test_break_even_calc.py` | `unittest` suite checking CSV/JSON parity, URL/date integrity, quota-cap flags, and exact break-even math across 0h, 5h, 18h, 36h, 240h, and 480h/yr. |
| `HUGGINGFACE-DATASET-CARD.md` | Standard Hugging Face Datasets YAML Frontmatter card ready for publishing to Hugging Face Datasets and archiving on Zenodo. |
| `LICENSE` | MIT License (`Copyright (c) 2026 PureKit Studio`). |

---

## 2026 Transcription Pricing, Upload Limits & Privacy Matrix

*All entries verified `2026-12-25` against published vendor pricing and help documentation. Subscriptions separate upfront annual pricing from month-to-month rates. Note: Direct automated HTTP requests to TurboScribe and Rev returned HTTP 403 on `2026-12-19` and `2026-12-25`; those entries reflect public search summaries and December 2026 manual pricing audits—always verify live vendor checkout pages before purchasing.*

| Product | Entry Paid Plan | Effective Rate / Annual Cost | Monthly Billing (No Annual Lock-In) | Single-File Size & Duration Limits | Meeting Bot? | Deletion & AI Training Policy | Source (`2026-12-25`) |
|---|---|---|---|---|---|---|---|
| **Whisper (Local / CLI)** | Open-Source Local (`whisper.cpp`, `noScribe`, `aTrain`, `Vibe`) | **$0.00/hr** (`$0/yr`) | `$0.00/mo` | Hardware/disk-bound; no cloud cap | None (100% offline) | 100% local on user storage; zero remote upload or training | [github.com/openai/whisper](https://github.com/openai/whisper) |
| **PureKit** | Starter Prepaid Pack (`$9.99 / 20h`; also Creator `$24.99 / 60h`, Studio `$49.99 / 150h`) | **$0.50/hr** (`$9.99` pack, valid 3 full years*) | None | Desktop `4 GB+` browser-local audio extraction (0 bytes raw video uploaded on MP4/MOV/M4V/3GP/MKV/WebM/fMP4); mobile `150 MB` local cap; no fixed duration cap | None (file-based) | US (Virginia) or EU (European Union) temp storage auto-deleted after 48h or instant delete; zero AI training; exports SRT/DOCX/TXT; not HIPAA/BAA or SOC 2 | [purekittools.com/#pricing](https://purekittools.com/#pricing) |
| **PlainScribe** | Pay-As-You-Go Prepaid Credits | **$4.00/hr** (`$10` min top-up; credits valid 1 yr; first transcript up to 30 min free) | None | `1 GB` direct upload; `1-8 GB` video attempts browser-local extraction (`<= 1 GB` audio); no fixed duration cap | None (file-based) | Automatic cloud purge (documented 30-day default retention); requests provider AI training opt-outs where available (privacy policy notes upstream sub-processor exclusions cannot be guaranteed) | [plainscribe.com](https://www.plainscribe.com/) |
| **Sonix** | Standard Pay-As-You-Go (also Core `$250/yr`, Adv `$500/yr`, Pro `$800/yr`) | **$10.00/hr** PAYG | Core `$25.00/mo` (`5h/mo`); Pro `$80.00/mo` (`40h/mo`) | `16 GB` / `8 hours` (`480 min`) per file; `5 GB` base storage | None (file-based) | Cloud storage until user deletes (7d trash / 90d backups); **zero AI training (first-party or third-party) across all tiers by default**; SOC 2 Type II infrastructure (SOC 2 reports & HIPAA BAA Enterprise-only) | [sonix.ai/pricing](https://sonix.ai/pricing) |
| **Rev AI** | Essentials Seat Subscription (`5,000 AI min/mo`; Pro `$575.88/yr`; `$0.25/min` legacy / a la carte PAYG where available) | **$305.90/seat/yr** (`$25.49/mo` annual) | Essentials `$29.99/seat/mo`; Pro `$59.99/seat/mo` | `5 GB` standard upload (`20 GB` legal bulk; Rev AI API `2 GB / 17h`) | Optional on subscriptions | Cloud storage until deleted; default terms allow training proprietary ASR on Free/Essentials/Pro (opt-out & HIPAA BAA **Enterprise AI-only**) | [rev.com/pricing](https://www.rev.com/pricing) |
| **Rev Human** | Pay-As-You-Go Human Transcription | **$119.40/hr** (`$1.99/min`) | None | `5 GB` upload cap (`20 GB` legal bulk); human-proofread turnaround | None (file upload) | Human transcriptionists under NDA; cloud storage until deleted; non-HIPAA | [rev.com/pricing](https://www.rev.com/pricing) |
| **Notta** | Pro Annual (`1,800 min/mo` = `360h/yr`) | **$97.99/yr** (`$8.17/mo` annual) | `$13.49/mo` | **`1 GB audio / 10 GB video`** per file; paid `5 hours` (`300 min`; `3h` with diarization on select tiers); Free `3 min/file` | Yes (live bot + upload) | Persistent cloud archive until deleted (30d trash / 1-yr backups); unused monthly minutes reset without rollover; no documented self-serve cloud ASR opt-out on Free/Pro | [notta.ai/en/pricing](https://www.notta.ai/en/pricing) |
| **Otter.ai** | Pro Annual (`1,200 min/mo` = `240h/yr`) | **$99.96/user/yr** (`$8.33/mo` × 12 annual) | `$16.99/user/mo` | **`5 GB`** per file; Pro `90 min/conversation` & `10 file imports/mo`; Business `4h`; Free `30 min` & `3 lifetime imports` | Yes (default OtterPilot bot) | Persistent cloud archive; Privacy Policy (effective June 16, 2026) permits training proprietary AI on de-identified audio/transcripts; opted out by default only on Enterprise | [otter.ai/pricing](https://otter.ai/pricing) |
| **TurboScribe** | Unlimited Annual | **$120.00/yr** (`$10.00/mo` annual) | `$20.00/mo` | `5 GB` / `10 hours` (`600 min`) per file; `50-file` batch upload; Free `3 files/day` (`30 min`) | None (file-based) | Cloud library retains files until deleted (7d active / 90d backup purge on account deletion); states user files are not used for AI training | [turboscribe.ai/pricing](https://turboscribe.ai/pricing) |
| **Fireflies.ai** | Pro Annual (`8,000 min` storage/seat) | **$120.00/seat/yr** (`$10.00/mo` annual) | `$18.00/seat/mo` | Paid video `1.5-2.0 GB` (`200 MB` audio); `150-min` file / `2h` Pro meeting cap (`3,000 min/source/mo` external upload fair-use) | Yes (`Fred@fireflies.ai` default bot) | Retained up to storage cap until deleted; custom retention on Enterprise; states no AI model training | [fireflies.ai/pricing](https://fireflies.ai/pricing) |
| **Descript** | Hobbyist Annual (`10 media hrs/mo` = `120h/yr`) | **$192.00/yr** (`$16.00/mo` annual) | `$24.00/mo` | `10 GB` on Hobbyist (`Free 1 GB` / `Creator 20 GB` / `Business 50 GB`); no fixed single-file duration cap (bounded by `10h/mo` Media Hours + `400 AI credits`) | None (editor-first) | Cloud project sync & media storage until deleted; production models do not train by default (internal R&D opt-in toggleable); dual-metered (`Media Hours` + `AI Credits`) | [descript.com/pricing](https://www.descript.com/pricing) |

*\*PureKit prepaid packs are valid for 3 full years subject to mandatory local consumer law where applicable.*

---

## Technical & Selection Q&A (Ready for GitHub Discussions)

The four Q&A entries below address recurring buyer and engineering questions surfaced by this benchmark and are formatted for direct posting into GitHub Discussions once the repository is live.

### Q1: When is a pay-as-you-go transcription hour pack cheaper than a flat-rate annual subscription in 2026?

**Direct answer**: On entry-tier pricing, a prepaid hour pack at `$0.50/hr` (`$9.99 / 20h`) stays cheaper than a `$120/yr` flat-rate annual unlimited subscription up to **240 hours per year** (`12 packs = $119.88/yr`). Above **240–360 hours/year** (roughly 20–30 hours every single month, depending on whether you compare entry `$0.50/hr` packs or bulk `$0.33/hr` packs), flat-rate annual subscriptions such as TurboScribe Unlimited (`$120/yr`) or offline local Whisper (`$0/yr`) deliver a lower effective hourly cost.

- **Low volume (`5 hrs/yr` = `15 hrs / 3 yrs`)**: Local Whisper `$0.00`, PureKit Starter `$9.99` (1 pack over 3 years), PlainScribe `$60.00`, Sonix `$150.00`, Notta Pro `$293.97`, Otter Pro `$299.88`, TurboScribe `$360.00`, Fireflies Pro `$360.00`, Descript Hobbyist `$576.00`, Rev AI Essentials `$917.70` *(or `$225.00` where legacy `$0.25/min` à la carte AI PAYG is available)*.
- **High volume (`480 hrs/yr` = `40 hrs/mo`)**: Local Whisper `$0.00`, TurboScribe Unlimited `$120.00/yr` (`$0.25/hr`), Fireflies Pro `$120.00/seat/yr` *(requires deleting older meetings to stay within Fireflies Pro's `8,000-min` / ~133-hr total storage cap)*, PureKit Starter `$239.76/yr` (`$0.50/hr`, or ~$160/yr on `$49.99/150h` Studio packs), Rev AI Essentials `$305.90/yr` (`$0.64/hr`, up to `1,000 hrs/yr`). Capped annual plans (Descript Hobbyist `120h/yr`, Otter Pro `240h/yr`, Notta Pro `360h/yr`) exceed their included quota and require tier upgrades or extra seats.

### Q2: Which transcription tools handle 4 GB+ video files without hitting upload size caps or browser OOM crashes?

**Direct answer**: Cloud services with explicit large-file caps above 4 GB include **Sonix** (`16 GB / 8h`), **Descript** (`10 GB` on Hobbyist, `20 GB` Creator, `50 GB` Business; no fixed single-file duration cap), **Notta** (`10 GB video` / `1 GB audio`), **TurboScribe** (`5 GB / 10h`), **Rev** (`5 GB`), and **Otter.ai** (`5 GB` per file, though constrained by `90 min` / `10 imports/mo` on Pro), while **offline local Whisper** (`whisper.cpp` / `noScribe`) has no cloud upload cap at all. For browser-based workflows that avoid uploading raw multi-gigabyte video frames, **PureKit** uses sparse `File.slice()` ISO BMFF byte-range parsing (handling 64-bit `largesize`/`co64` boxes) plus Web Worker demuxing to extract only the audio stream locally on desktop browsers (avoiding full-file `ffmpeg.wasm` `MEMFS` memory spikes), and **PlainScribe** attempts browser-local audio extraction for `1–8 GB` videos when the resulting audio stays under `1 GB`.

By contrast, tighter external caps apply to **Fireflies.ai** (`1.5–2.0 GB` paid video / `200 MB` audio), **Descript Free** (`1 GB`), **Otter.ai Free** (`3 lifetime imports` / `30 min`), and **Notta Free** (`3 min/file`).

### Q3: Which audio/video transcription services do not join live meetings with a bot and do not train AI models on customer files?

**Direct answer**: File-based tools that never join Zoom, Google Meet, or Microsoft Teams calls include **Whisper (Local / CLI)**, **PureKit**, **PlainScribe**, **Sonix**, **TurboScribe**, **Descript**, and **Rev Human** (with **Rev AI** also supporting bot-free file uploads). On data retention and AI training:

- **Zero remote upload**: Local Whisper (`whisper.cpp`, `noScribe`, `aTrain`, `Vibe`) keeps 100% of bytes on local disk.
- **Short automatic cloud purge**: PureKit auto-deletes temporary US/EU storage after **48 hours** (or on instant manual delete) with zero AI training across all tiers; PlainScribe documents automatic cloud deletion after a default retention window (30 days).
- **All-tier default no-training & enterprise certifications**: **Sonix** guarantees zero first-party or third-party AI training across all tiers by default and runs on SOC 2 Type II infrastructure (with SOC 2 reports and HIPAA BAAs restricted to custom Enterprise / Medical Enterprise); **TurboScribe** and **Fireflies.ai** state customer files are not used for AI training; **Descript** does not train production models by default (internal R&D sharing is opt-in and toggleable).
- **Enterprise-gated opt-out caveats**: **Otter.ai**'s Privacy Policy (effective June 16, 2026) permits training proprietary AI on de-identified audio and transcripts (opted out by default only on Enterprise), and **Rev**'s default terms allow training proprietary ASR models on Free/Essentials/Pro with opt-out and HIPAA BAA restricted to **Enterprise AI-only** plans (human transcription is non-HIPAA).

### Q4: When should you choose offline local Whisper or human transcription over cloud AI tools?

**Direct answer**: Choose **offline local Whisper** (`whisper.cpp`, `faster-whisper`, `MacWhisper` Free, `noScribe`, `aTrain`, `Vibe`) when you have an Apple Silicon Mac (M1–M4) or NVIDIA GPU, zero budget, or air-gapped academic IRB / confidentiality rules that prohibit any cloud upload. Choose **human transcription** (such as **Rev Human** at `$1.99/min` = `$119.40/hr` for non-HIPAA review, or a specialist legal/medical court-reporting vendor) when heavy crosstalk, strong domain jargon, or legal/broadcast verbatim standards require human proofreading beyond automated ASR accuracy.

---

## Related References & Companion Documentation

- **Interactive Web Cost Calculator**: https://purekittools.com/tools/transcription-cost-calculator — browser-based 1-year and 3-year break-even calculator built on this same December 2026 pricing dataset.
- **2026 Upload Size & Duration Limits Compared**: https://purekittools.com/use-cases/transcription-upload-limits-compared — cross-vendor breakdown of single-file GB limits, duration caps, and browser-local extraction boundaries.
- **2026 Side-by-Side Comparison Matrix**: https://purekittools.com/compare — interactive pricing, upload limit, and privacy reference table aligned with the December 2026 baseline.
- **2026 Transcription Pricing Reality Check**: https://purekittools.com/guides/transcription-pricing-reality-check-2026 — written break-even walkthrough covering occasional, bi-weekly, and high-volume transcription workloads.
- **Hugging Face Datasets Mirror (Interactive Parquet Viewer)**: https://huggingface.co/datasets/purekit-studio/ai-transcription-pricing-upload-limits-benchmark-2026 — live browsable MIT dataset card and Parquet table mirror.
- **Companion Verification Repository**: https://github.com/purekit-studio/purekit-benchmarks-and-privacy — reproducible browser DevTools 0-byte raw video upload audit guide and data lifecycle specification.

---

## Citation & Permanent Archive (Zenodo DOI)

This dataset is permanently archived on **Zenodo (CERN)** for reproducible academic, journalism, and procurement citations:

- **Zenodo Record**: https://zenodo.org/records/25631451
- **Version 1.0.0 DOI**: `10.5281/zenodo.25631451` (https://doi.org/10.5281/zenodo.25631451)
- **All-Versions Concept DOI**: `10.5281/zenodo.25631450` (https://doi.org/10.5281/zenodo.25631450)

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
  doi          = {10.5281/zenodo.25631451},
  url          = {https://doi.org/10.5281/zenodo.25631451}
}
```

---

## Maintainer Disclosure, Corrections & Trademarks

- **Neutrality & Conflict-of-Interest Disclosure**: This open benchmark repository is maintained by **PureKit Studio** under the MIT License. PureKit (`purekittools.com`) appears strictly as one neutral row using the same schema and entry-tier cost rules as the other 10 products, and the calculator explicitly highlights workloads where local Whisper, TurboScribe Unlimited, Sonix, or Rev are cheaper or better suited.
- **How to Submit Corrections**: Vendor pricing and upload caps change frequently. Pull requests or Issues updating any row are welcome—please include the official vendor pricing/help URL and ISO verification date (`YYYY-MM-DD`).
- **Trademark Notice**: All product names and trademarks—including Whisper, OpenAI, Otter.ai, TurboScribe, Sonix, Descript, Rev, Notta, PlainScribe, Fireflies.ai, Zoom, Google Meet, and Microsoft Teams—belong to their respective owners and are cited solely for factual, descriptive comparison. PureKit Studio is not affiliated with or endorsed by any listed vendor.
