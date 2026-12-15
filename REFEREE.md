# Independent Clean-Room Referee Report

**Target Repository:** `noaa-seabed-wreck-audit-2026`  
**Audit Mode:** Independent adversarial `CLEAN_ROOM` review (Round 1 + Round 2 verification)  
**Date:** 2026-12-15  

---

## 1. Executive Summary

This repository provides a reproducible, coordinate-redacted open-science audit of **38 public NOAA NCEI multibeam BAG tiles** across **19 NOS hydrographic surveys (`2,731.99 km²`, `0.5–8.0 m` resolution)**, including a slope-invariant bathymetric anomaly detector (`src/detector.py`), relative-annulus 300 kHz backscatter calibration (`src/backscatter.py`), ENC symbol offset/omission aggregation (`src/enc_audit.py`), publication figures (`plots/`), and automated verification (`tests/test_audit.py`).

Round 1 flagged one blocking coordinate-redaction leak in `tests/test_audit.py` along with one figure-label overlap and three minor numerical/schema cleanups (`ACCEPT_WITH_EDITS`). In Round 2, all five findings were independently re-verified and confirmed resolved.

---

## 2. Round 1 Findings & Round 2 Resolution

| # | Round 1 Finding | Round 2 Verification |
| :-: | :--- | :--- |
| 1 | **Blocking:** `tests/test_audit.py` stored split 3-decimal coordinate tuples and target-identifying comments in `_forbidden_coordinate_tokens()`. | **RESOLVED.** All target-specific tuples and comments removed. Replaced with a generic study-region precision-coordinate regex (`REGION_COORD_RE`), `redacted_targets.json` schema gate (`coordinates == "REDACTED"` and forbidden coordinate keys), and PNG metadata gate. |
| 2 | **Figure Overlap:** `plots/enc_offset_audit_summary.png` Panel A `"200 m strict ENC buffer"` overlapped the *SS Lancing* bar; Panel B `"Natural Reef"` crossed the `x = 8.0` dashed line. | **RESOLVED.** Regenerated figure visually inspected: Panel A uses a legible dark callout box with arrow; Panel B label sits cleanly to the left of the `x = 8.0` gate line. |
| 3 | **Regional Area Rounding:** `REPORT.md` Section 2 listed `1,125.38 km²` (Great Lakes) and `172.88 km²` (Mid-Atlantic) vs. `1,125.37` and `172.89` in `data/survey_inventory.json`. | **RESOLVED.** `REPORT.md` Section 2 now matches `data/survey_inventory.json` exactly (`1,125.37 + 155.70 + 172.89 + 1,278.03 = 2,731.99 km²`). |
| 4 | **Even-Length Median:** `src/enc_audit.py` computed `sorted(offsets)[len(offsets) // 2]` (`329.0`) instead of the true median (`314.5`). | **RESOLVED.** Updated to `statistics.median(offsets)` (`314.5 m`) and asserted in `tests/test_audit.py`. |
| 5 | **Field Naming:** `data/redacted_targets.json` used `"isolation"` on two different scales (`0.99` vs. `9.7`). | **RESOLVED.** Disambiguated to `quadrant_isolation` (`0.99`) and `annulus_isolation_ratio` (`9.7`). |

---

## 3. Final Verification Summary

- **Reproduction & Tests:** `python -m src.enc_audit`, `python -m src.make_figures`, and `python -m pytest -v tests/test_audit.py` all exit `0` with **6/6 tests passing**.
- **Visual Inspection:** Both `plots/shipwrecks_receipt_redacted.png` and `plots/enc_offset_audit_summary.png` are crisp, legible, free of label overlaps, use relative-meter axes only for redacted targets, and carry clean Matplotlib-only PNG metadata.
- **Coordinate-Redaction & Privacy Gate:** Zero exact or reconstructible WGS84/UTM coordinates of unidentified targets, zero personal emails, zero local filesystem paths, and zero off-topic strings appear anywhere in the repository or PNG metadata.
- **Scientific Rigor & Disclosures:** Status label (`independently checked`) is accurate; key limitations (`E01428_1of1_A005` glacial erratic caveat requiring AUV/ROV or backscatter, exclusion of Variable-Resolution BAG tiles) are honestly stated; prior art is properly credited in `PRIOR_ART.md`; dual licensing (MIT + CC-BY-4.0) is clear; and AI assistance is truthfully disclosed in `README.md` and `REPORT.md`.

---

VERDICT: ACCEPT
