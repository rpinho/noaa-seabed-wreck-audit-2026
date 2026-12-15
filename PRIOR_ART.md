# Prior-Art Survey: Automated Multibeam Shipwreck Detection & Public Bathymetry Audits

This document records the public open-source software, peer-reviewed literature, and community workflows checked before releasing this audit.

## 1. Open-Source Software & Data Standards

| Repository / Project | Modality & Scope | Relationship to This Audit |
| :--- | :--- | :--- |
| `OpenNavigationSurface/BAG` | Official Bathymetric Attributed Grid (BAG / HDF5) specification and C++/Python libraries | Underlying open format of all 38 NOAA NCEI NOS hydrographic grids audited here. |
| `dwcaress/MB-System` | Open-source swath sonar processing suite for multibeam bathymetry and backscatter | Standard upstream processing toolchain for raw multibeam sonar swaths prior to NCEI gridding. |
| `umfieldrobotics/ShipwreckFinderQGISPlugin` | QGIS plugin for deep-learning shipwreck segmentation in MBES bathymetry (University of Michigan Field Robotics Lab) | Closest direct open-source precedent; uses learned segmentation trained on NOAA, Thunder Bay NMS, and INFOMAR multibeam grids. Our pipeline provides a lightweight, zero-training, physics-calibrated baseline (slope-invariant Gaussian residual + annular plane detrending + 4-quadrant isolation + 300 kHz MBAB contrast). |
| `umfieldrobotics/noaa_mbes_shipwreckfinder_model` | Training code and demo notebook for MBES shipwreck segmentation on NOAA bathymetry | Reference benchmark for learned vs. physics-based detectors on NOAA NCEI grids. |
| `firekeepers/DCBD` | Unsupervised domain-adaptive shipwreck detection in side-scan sonar (SSS) imagery | Complementary modality (SSS imagery rather than gridded BAG elevation + MBAB). |

## 2. Peer-Reviewed & Preprint Literature

- **Sheppard et al. (2025), arXiv:2509.21386** — *ShipwreckFinder: A QGIS Tool for Shipwreck Detection in Multibeam Sonar Data* (University of Michigan; trained on NOAA, Thunder Bay NMS, and Ireland INFOMAR MBES datasets with synthetic wreck augmentation).
- **Sethuraman et al. (2024/2025), arXiv:2401.14546 (*IJRR* 2025)** — *Machine Learning for Shipwreck Segmentation from Side Scan Sonar Imagery: Dataset and Benchmark* (introduces the open-source **AI4Shipwrecks** benchmark from Thunder Bay NMS AUV surveys).
- **MDPI *Remote Sensing* / *JMSE* (2024–2026)** — Recent literature on real-time AUV shipwreck detection using YOLO-family models on shaded-relief bathymetry and direction-aware side-scan sonar segmentation.
- **Esri / ArcGIS Marine & University of Southampton workflows** — Two-stage topographic position index (TPI) + slope/curvature filtering followed by object detection on NOAA BAG hillshades.

## 3. Public Data Registries & Search Scope Limits

All uncataloged anomalies in this audit were cross-checked programmatically against:
- **NOAA ENC Direct to GIS** (`enc_general`, `enc_approach`, `enc_coastal`, `enc_harbour`, `enc_berthing` wreck & obstruction layers, which superseded the retired legacy AWOIS web service).
- **NOAA AWOIS Legacy FeatureServers** (Wrecks and Obstructions).
- **State & Regional Registries:** Florida FWC Artificial Reef Locations, North Carolina DMF Reef Guide, Michigan DNR / MUPC Shipwreck Locations, Massachusetts BUAR Exempted Shipwreck Sites, Northeast Ocean Data Portal (NEODP), NOAA Stellwagen Bank NMS, and NOAA Monitor NMS.
- **NOAA Descriptive Reports (DRs):** `H13428_DR.pdf`, `H13252_DR.pdf`, `W00658_DR.pdf`, `H13993_DR.pdf`, and `E01428_Metadata.pdf`.

**Scope Limit:** Absence from public federal/state GIS registries does not imply absence from confidential state archaeological inventories, unpublished NOAA Final Feature Files (FFFs), or BOEM Section 106 lessee reports. For that reason, exact coordinates of all unidentified or uncharacterized targets were reported confidentially to the relevant agencies (NOAA FKNMS, Michigan DNR, and BOEM Marine Archaeology) and are strictly redacted from this public release.
