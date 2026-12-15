# NOAA NCEI Multibeam Seabed Wreck & ENC-Offset Audit (2026)

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25260357.svg)](https://doi.org/10.5281/zenodo.25260357)
[![License: MIT / CC-BY-4.0](https://img.shields.io/badge/License-MIT%20%2F%20CC--BY--4.0-blue.svg)](LICENSE)

A **coordinate-redacted** open-science audit of **38 public NOAA NCEI Bathymetric Attributed Grid (BAG) multibeam tiles** across **19 NOS hydrographic surveys (`2,731.99 km²`, `0.5–8.0 m` resolution)** spanning the Great Lakes, Florida Straits, US Mid-Atlantic Shelf, and Gulf of Maine.

> **Maritime Archaeology Coordinate-Protection Notice:** Exact WGS84 latitude/longitude and UTM coordinates for all unidentified or uncharacterized historic shipwrecks are **strictly redacted** from this repository, its data tables, and its figures. Full coordinates were reported confidentially to NOAA Florida Keys National Marine Sanctuary (FKNMS), Michigan DNR, and BOEM Marine Archaeology. This redaction invariant is enforced automatically by `tests/test_audit.py`.

## Key Findings

1. **Agency-Confirmed Unidentified Shipwrecks (Coordinates Redacted):**
   - **Off Key West (`NOAA H13428`, Target `H13428_4m_S004`):** Intact `37 × 16 m` steel hull at `-54.4 m` (`+3.55 m` relief, twin ~100 m Gulf Stream scour trenches, `2,400 m` from nearest ENC wreck). Paired 300 kHz multibeam acoustic backscatter confirms a strong metallic return (**`+10.39 dB / +7.4σ`** on `R/V Benthos`, **`+8.82 dB / +4.7σ`** on `R/V Substantial`). Confirmed unidentified by NOAA FKNMS Maritime Archaeologist Matthew Lawrence (Dec 15, 2026).
   - **West Straits of Mackinac (`NOAA H13252`, Target `H13252_200cm_C004` = Site `20EM203`):** `15.4 × 5.6 m` twin-walled relief structure at `-31.0 m` (`+2.27 m` relief, `27.5°` edge slope, `2,093 m` from nearest ENC wreck). Confirmed as an unidentified late-19th-century wooden sailing-craft / schooner fragment (`20EM203`) by Michigan State Maritime Archaeologist Wayne Lusardi, MI DNR (Dec 15, 2026).
   - **Gulf of Maine / Outer Cape Cod (`NOAA E01428`, Target `E01428_1of1_A005`):** `36.2 × 16.3 m` hull-like feature at `-193.9 m` with a `200 m+` current-scour wake (`8,517 m` from nearest ENC wreck, BOEM Lease Blocks OCS-A 0567/0568). Reported to BOEM Marine Archaeology (Dec 15, 2026) for Section 106 review.

2. **Systematic NOAA ENC Symbol Offsets (`188–662 m`) & Omissions (`2.9–7.8 km`):**
   - Across 8 audited public historic wrecks (*Northwest*, *Maitland* vicinity, *SS John B. Cowle*, *SS Samuel Mather*, *MV Empire Gem*, *SS Kassandra Louloudis*, *F/V Northern Voyager*, and `H13252_200cm_C003`), live NOAA ENC Direct symbols are displaced by **`188.2–662.0 m`** from the true multibeam hulls.
   - Six major historic shipwrecks—including **4 Lake Superior wrecks** (*SS Superior City*, *SS Zillah*, *SS Comet*, *SS John M. Osborn*) and 2 Cape Hatteras wrecks (*SS Lancing*, *SS Merak*)—are completely omitted from live NOAA ENC Direct (`2.9–7.8 km` from the nearest charted ENC wreck) despite high-SNR visibility (`+3.8` to `+15.7 m` relief) in public NCEI BAG grids.

## Publication Figures

![Coordinate-Redacted Multibeam & 300 kHz Backscatter Receipts](plots/shipwrecks_receipt_redacted.png)

![NOAA ENC Symbol Offsets and 300 kHz Backscatter Calibration](plots/enc_offset_audit_summary.png)

## One-Command Reproduction & Verification

```bash
python3 -m src.enc_audit
python3 -m src.make_figures
python3 -m pytest -v tests/test_audit.py
```

## Repository Contents

- [`REPORT.md`](REPORT.md) — Full coordinate-redacted technical audit report.
- [`PRIOR_ART.md`](PRIOR_ART.md) — Prior-art survey and registry search scope limits.
- [`REFEREE.md`](REFEREE.md) — Independent blind clean-room referee audit report.
- [`src/detector.py`](src/detector.py) — Slope-invariant Gaussian residual + annular plane-detrending shipwreck detector.
- [`src/backscatter.py`](src/backscatter.py) — Relative-annulus 300 kHz MBAB contrast and acoustic shadow calibration.
- [`src/enc_audit.py`](src/enc_audit.py) & [`src/make_figures.py`](src/make_figures.py) — Audit aggregation and figure reproduction.
- [`data/`](data/) — Machine-readable survey inventory, ENC-offset audit, backscatter calibration, and redacted target tables.
- [`tests/test_audit.py`](tests/test_audit.py) — Automated numerical verification and strict coordinate-redaction/privacy gate.

## Citation & AI-Assistance Disclosure

**Author:** Ricardo Pinho (ORCID: `0009-0006-2744-2599`)  
**Zenodo Version DOI:** `10.5281/zenodo.25260357` (`https://doi.org/10.5281/zenodo.25260357`)  
**Zenodo Concept DOI:** `10.5281/zenodo.25260356` (`https://doi.org/10.5281/zenodo.25260356`)  
**Citation:** Pinho, R. (2026). *Coordinate-Redacted NOAA NCEI Multibeam Seabed Wreck & ENC-Offset Audit (2026)* (v1.0.0) [Dataset]. Zenodo. https://doi.org/10.5281/zenodo.25260357  
**AI-Assistance Disclosure:** Ricardo Pinho directed the research scope, agency outreach, and coordinate-protection policy; AI agents assisted with NOAA API queries, multibeam grid analysis, visualization, and documentation. All calculations, detector gates, and coordinate-redaction invariants were independently checked via a blind clean-room referee (`REFEREE.md`) and `pytest`.  
**License:** Code under MIT; data tables, figures, and documentation under CC-BY-4.0.
