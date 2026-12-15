# Coordinate-Redacted NOAA NCEI Multibeam Seabed Wreck & ENC-Offset Audit (2026)

**Status Label:** `independently checked` (automated blind-referee verification + agency confirmation of unidentified status for Key West `H13428_4m_S004` and Mackinac `20EM203`; BOEM review pending for `E01428_1of1_A005`).  
**Coverage:** **38 unique public NOAA NCEI BAG multibeam tiles** across **19 NOAA NOS hydrographic surveys** (`0.5 m – 8.0 m` native grid resolution), totaling **`2,731.99 km²`** of valid seafloor across four US maritime regions.

---

## 1. Maritime Archaeology Coordinate-Protection Policy

In accordance with maritime archaeology site-protection standards, **exact geographic coordinates (WGS84 latitude/longitude and UTM easting/northing) of all unidentified or uncharacterized historic shipwrecks are strictly redacted** from this repository, its data tables, and its figures. Full coordinates were transmitted confidentially to the appropriate federal and state maritime archaeologists:

- **Off Key West (`NOAA H13428`, Target `H13428_4m_S004`):** Confirmed unidentified by NOAA Florida Keys National Marine Sanctuary (FKNMS) Maritime Archaeologist Matthew Lawrence (Dec 15, 2026).
- **West Straits of Mackinac (`NOAA H13252`, Target `H13252_200cm_C004` = Michigan Site `20EM203`):** Confirmed as an unidentified late-19th-century wooden sailing-craft / schooner fragment (`20EM203`) by Michigan State Maritime Archaeologist Wayne Lusardi, Michigan DNR (Dec 15, 2026).
- **Gulf of Maine / Outer Cape Cod (`NOAA E01428`, Target `E01428_1of1_A005`):** Reported confidentially to BOEM Marine Archaeology for Section 106 review (Dec 15, 2026).

This redaction policy is enforced automatically in code by `tests/test_audit.py`, which scans every text file, JSON table, and PNG metadata block in the repository to guarantee zero leaked coordinate substrings.

---

## 2. Public NOAA NCEI Multibeam Survey Inventory

All bathymetric grids were downloaded directly from NOAA's public NOS Hydrographic Survey archive (`https://data.ngdc.noaa.gov/platforms/ocean/nos/coast/`) and cross-referenced against live **NOAA ENC Direct to GIS** (`https://encdirect.noaa.gov/arcgis/rest/services/encdirect/`). Full per-tile metadata is in [`data/survey_inventory.json`](data/survey_inventory.json).

| Region | Unique Surveys | Unique BAG Tiles | Resolution | Valid Seafloor Area (km²) |
| :--- | :---: | :---: | :---: | :---: |
| Great Lakes (Lakes Michigan & Superior) | 9 (`H13252`, `H13522`–`H13524`, `H13638`, `H13808`, `H14199`–`H14201`) | 18 | 0.5–8.0 m | 1,125.37 |
| Florida Straits & Atlantic Shelf | 3 (`H13427`, `H13428`, `H14192`) | 4 (+ 3 MBAB) | 1.0–4.0 m | 155.70 |
| US Mid-Atlantic Shelf (Cape Hatteras / VA Capes) | 3 (`W00658`, `W00662`, `H12859`) | 9 | 0.5–4.0 m | 172.89 |
| Gulf of Maine / Mass Bay / Outer Cape Cod | 4 (`H13993`, `E01096`, `E01428`, `W00384`) | 7 | 1.0–4.0 m | 1,278.03 |
| **Total** | **19 Surveys** | **38 BAG Tiles** | **0.5–8.0 m** | **2,731.99 km²** |

---

## 3. Calibrated Detection & Backscatter Verification Pipeline

### 3.1 Bathymetric Anomaly Detection (`src/detector.py`)
1. **Slope-Invariant Local Residual:** Computes NaN-aware normalized Gaussian background subtraction `resid = z - G(z·M)/G(M)` so regional continental-slope tilts (1–3% off Key West) do not inflate noise floors.
2. **Annular Robust Plane Detrending:** Fits a two-pass MAD-clipped linear plane in an outer seafloor annulus (`16–48 m` outside the hull footprint, requiring `≥ 45%` valid pixels) to measure exact local prominence and surrounding seabed roughness (`MAD`).
3. **Hull Morphology & Clutter Rejection:** Filters by prominence (`≥ 1.5 m`), oriented PCA length (`15–160 m`), aspect ratio (`1.9–9.0`), 90th-percentile perimeter edge slope (`≥ 12°`), flat-seabed isolation (`MAD ≤ 0.35 m`, `SNR ≥ 7.5`), 4-quadrant outer-ring isolation (`≥ 0.45`), and submerged depth (`≤ -1.5 m`, rejecting piers and breakwaters).

### 3.2 300 kHz Multibeam Acoustic Backscatter Calibration (`src/backscatter.py`)
For `NOAA H13428` off Key West, paired 2 m 300 kHz multibeam acoustic backscatter (MBAB) GeoTIFFs from two independent survey vessels (`R/V Benthos` and `R/V Substantial`) were evaluated relative to each target's local flat-sand annulus (`45–95 m`) to remove inter-vessel calibration offsets. All four known steel shipwreck positive controls (*Cayman Salvage Master*, steel barge *Lola*, charted deep wreck `H13428_4m_S001`, and M/V *Adolphus Busch Sr.*) exhibited `ΔMax = +11.02 to +17.95 dB` (`+3.9σ` to `+9.6σ`) paired with coherent acoustic shadows, whereas natural carbonate hardbottom (`A004`) showed negligible on-hull contrast (`+0.66 dB / +0.2σ`, `ΔMax = +6.62 dB`).

---

## 4. Coordinate-Redacted Unidentified Targets

Detailed relative-meter bathymetry, 300 kHz backscatter, and cross-section profiles for the two agency-confirmed unidentified shipwrecks are shown in [`plots/shipwrecks_receipt_redacted.png`](plots/shipwrecks_receipt_redacted.png), and machine-readable metrics are stored in [`data/redacted_targets.json`](data/redacted_targets.json).

| Target ID | Survey / Region | Coordinates | Depth (m) | Footprint (m) | Relief (SNR) | Nearest ENC | Agency Confirmation / Status |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| **`H13428_4m_S004`** | `H13428` / Off Key West, FL | **REDACTED** | -54.4 | 37.0 × 16.0 | +3.55 m (10.0σ) | 2,400 m | **Confirmed unidentified** by NOAA FKNMS (Dec 15, 2026). 300 kHz MBAB confirms steel/hard hull: **`+10.39 dB (+7.4σ)`** (`R/V Benthos`), **`+8.82 dB (+4.7σ)`** (`R/V Substantial`), on-hull mean `+5.20 dB`, with twin ~100 m scour trenches. |
| **`H13252_200cm_C004`** (`20EM203`) | `H13252` / West Straits of Mackinac, MI | **REDACTED** | -31.0 | 15.4 × 5.6 | +2.27 m (15.2σ) | 2,093 m | **Confirmed unidentified late-19th-century wooden sailing-craft / schooner fragment (`20EM203`)** by Michigan DNR (Dec 15, 2026). Twin parallel walls (`27.5°` p90 slope) on flat `0.15 m` MAD silt/clay lakebed. |
| **`E01428_1of1_A005`** | `E01428` / Gulf of Maine (BOEM OCS-A 0567/0568) | **REDACTED** | -193.9 | 36.2 × 16.3 | +3.18 m (13.3σ) | 8,517 m | **Reported to BOEM Marine Archaeology** (Dec 15, 2026). Isolated hull-like feature with `200 m+` scour wake on flat Wilkinson Basin mud; requires AUV/ROV or backscatter to distinguish vessel from glacial erratic. |

---

## 5. NOAA ENC Symbol Offset & Omission Audit (Publicly Documented Wrecks)

A systematic secondary finding of this audit is that live NOAA ENC Direct wreck symbols frequently lag modern 1–4 m NCEI multibeam surveys, exhibiting **188–662 m positional offsets** across 8 audited public wrecks and **complete ENC omissions (2.9–7.8 km from the nearest charted ENC wreck)** for 6 major historic shipwrecks—including **4 historic Lake Superior wrecks** (*SS Superior City*, *SS Zillah*, *SS Comet*, and *SS John M. Osborn*) and 2 iconic Cape Hatteras wrecks (*SS Lancing* and *SS Merak*). Full structured records are in [`data/enc_offset_audit.json`](data/enc_offset_audit.json) and visualized in [`plots/enc_offset_audit_summary.png`](plots/enc_offset_audit_summary.png).

| Public Vessel | Survey / Region | Depth (m) | Measured Size (m) | Relief (m) | Nearest ENC (m) | Audit Category |
| :--- | :--- | :---: | :---: | :---: | :---: | :--- |
| **SS *John B. Cowle* (1909)** / *Vienna* area | `H13524` / L. Superior (Whitefish Bay) | -45.1 | 63.5 × 16.6 | +6.53 | **188.2** | ENC Symbol Offset |
| **MV *Empire Gem* (1942)** | `W00658` / Cape Hatteras, NC | -41.5 | 66.4 × 23.5 | +5.26 | **207.0** | ENC Symbol Offset |
| **Bark *Maitland* (1871)** vicinity | `H13252` / L. Michigan (Straits of Mackinac) | -25.2 | 28.2 × 8.7 | +5.43 | **226.0** | ENC Symbol Offset |
| **Schooner-barge *Northwest* (1873)** | `H13252` / L. Michigan (Straits of Mackinac) | -21.4 | 70.0 × 18.0 | +3.21 | **300.0** | ENC Symbol Offset |
| **SS *Kassandra Louloudis* (1942)** | `W00658` / Cape Hatteras, NC | -20.9 | 95.9 × 24.6 | +2.59 | **329.0** | ENC Symbol Offset |
| **SS *Samuel Mather* (1891)** | `H13522` / L. Superior (Whitefish Bay) | -49.4 | 76.1 × 16.2 | +7.83 | **334.2** | ENC Symbol Offset |
| **F/V *Northern Voyager* (1997)** | `H13993` / Off Gloucester, MA | -49.6 | 41.6 × 12.9 | +5.35 | **362.2** | ENC Symbol Offset |
| **West Straits Charted Wreck** (`H13252_200cm_C003`) | `H13252` / L. Michigan (Straits of Mackinac) | -30.3 | 26.8 × 10.4 | +7.47 | **662.0** | ENC Symbol Offset |
| **SS *Lancing* (1942)** | `W00658` / Cape Hatteras, NC | -47.2 | 145.5 × 26.6 | +10.07 | **2,931** | Omitted from ENC Direct |
| **SS *Merak* (1918)** | `W00658` / Cape Hatteras, NC | -40.0 | 40.1 × 16.7 | +3.84 | **2,983** | Omitted from ENC Direct |
| **SS *Zillah* (1926)** | `H13522` / L. Superior (Whitefish Bay) | -75.5 | 64.0 × 18.1 | +9.16 | **3,777** | Omitted from ENC Direct |
| **SS *John M. Osborn* (1884)** | `H13523` / L. Superior (Shipwreck Coast) | -51.6 | 43.9 × 12.6 | +7.01 | **3,830** | Omitted from ENC Direct |
| **SS *Superior City* (1920)** | `H13522` / L. Superior (Whitefish Bay) | -77.8 | 37.7 × 17.7 | +15.71 | **6,992** | Omitted from ENC Direct |
| **SS *Comet* (1875)** | `H13522` / L. Superior (Whitefish Bay) | -69.1 | 25.5 × 12.9 | +10.23 | **7,751** | Omitted from ENC Direct |

---

## 6. Explicit Limitations & AI-Assistance Disclosure

- **Limitations:** Gridded 2–4 m bathymetry alone cannot distinguish steel hulls from large glacial erratics in deep glaciated basins (`E01428_1of1_A005` at `-193.9 m` requires AUV/ROV or sidescan backscatter verification). Variable-Resolution (VR) BAG tiles (e.g., `H13525` in Lake Superior) were excluded from this fixed-grid pass.
- **AI-Assistance Disclosure:** Ricardo Pinho directed the research scope, agency outreach, and coordinate-protection policy; AI coding/analysis agents assisted with NOAA API queries, multibeam grid processing, visualization, and documentation. All numbers, detector behavior, figures, and coordinate-redaction invariants were independently verified by a blind clean-room referee (`REFEREE.md`) and automated `pytest` suite (`tests/test_audit.py`).
