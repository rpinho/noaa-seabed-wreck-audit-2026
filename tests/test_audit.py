"""Automated verification and coordinate-redaction gate for the NOAA seabed wreck audit."""

from __future__ import annotations

import json
import re
from pathlib import Path

import numpy as np
from PIL import Image

from src.backscatter import evaluate_backscatter_patch
from src.detector import DetectorConfig, detect_anomalies, haversine_m
from src.enc_audit import compute_audit_summary


REPO_ROOT = Path(__file__).resolve().parent.parent

# Generic coordinate-redaction patterns: prohibit any >=3-decimal coordinate in study
# degree cells (Key West 24N/81W, Cape Cod 41-42N/69-70W, Straits of Mackinac 45N/84W),
# any DMS string, or any 6-7 digit UTM easting/northing coordinate pair.
REGION_COORD_RE = re.compile(
    r"(?:(?<!\d)-?(?:24|41|42|45|69|70|81|84)\.\d{3,})"
    r"|(?:\b\d{2}°\s*\d{2}['′])"
)
EMAIL_RE = re.compile(r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}")


def test_haversine_known_distance() -> None:
    d = haversine_m(45.0, -85.0, 46.0, -85.0)
    assert 111_100.0 < d < 111_300.0
    assert haversine_m(25.0, -80.0, 25.0, -80.0) == 0.0


def test_synthetic_hull_detection_and_false_positive_rejection() -> None:
    """Detector recovers an injected hull on a sloped seabed and rejects mounds & breakwaters."""
    dx_m = 2.0
    ny, nx = 140, 140
    yy, xx = np.mgrid[0:ny, 0:nx]
    seabed = -54.0 + 0.015 * (xx * dx_m) - 0.010 * (yy * dx_m)

    # 1. Inject sharp rectangular 36 x 14 m steel hull rising +3.6 m at (70, 70)
    hull_mask = (np.abs(xx - 70) <= 9) & (np.abs(yy - 70) <= 3)
    seabed[hull_mask] += 3.6

    # 2. Inject broad gentle glacial mound at (25, 25): sigma = 20 m, +2.0 m (rejected)
    mound = 2.0 * np.exp(-(((xx - 25) * dx_m) ** 2 + ((yy - 25) * dx_m) ** 2) / (2 * 20.0**2))
    seabed += mound

    # 3. Inject shallow surface-piercing pier at (115, 115): peak at -0.5 m (rejected)
    pier_mask = (np.abs(xx - 115) <= 8) & (np.abs(yy - 115) <= 2)
    seabed[pier_mask] = -0.5

    hits = detect_anomalies(seabed, dx_m=dx_m, config=DetectorConfig())
    assert len(hits) == 1
    hit = hits[0]
    assert abs(hit.row_idx - 70.0) <= 1.5
    assert abs(hit.col_idx - 70.0) <= 1.5
    assert hit.prominence_m >= 3.0
    assert 30.0 <= hit.length_m <= 44.0
    assert hit.aspect_ratio >= 2.0
    assert hit.edge_slope_p90_deg >= 12.0


def test_backscatter_calibration_separation() -> None:
    """Synthetic steel hull triggers bright+shadow while natural reef mound triggers neither."""
    rng = np.random.default_rng(42)
    dx_m = 2.0
    base = -20.0 + rng.normal(0.0, 1.2, size=(101, 101))

    steel = base.copy()
    hull_mask = np.zeros_like(steel, dtype=bool)
    hull_mask[46:55, 42:59] = True
    steel[hull_mask] += 11.0
    steel[38:45, 42:59] -= 6.0
    m_steel = evaluate_backscatter_patch(steel, dx_m=dx_m, hull_relief_mask=hull_mask)
    assert m_steel.has_bright_return is True
    assert m_steel.has_acoustic_shadow is True
    assert m_steel.core_dmax_db >= 8.0
    assert m_steel.on_hull_dmean_db is not None and m_steel.on_hull_dmean_db >= 8.0

    reef = base.copy()
    reef[48:53, 48:53] += 1.5
    m_reef = evaluate_backscatter_patch(reef, dx_m=dx_m, hull_relief_mask=hull_mask)
    assert m_reef.has_bright_return is False
    assert m_reef.has_acoustic_shadow is False


def test_audit_summary_metrics_match_data() -> None:
    """Verify aggregate counts, areas, ENC offset bounds, median, and Lake Superior omissions."""
    summary = compute_audit_summary()
    inv = json.loads((REPO_ROOT / "data" / "survey_inventory.json").read_text(encoding="utf-8"))
    enc = json.loads((REPO_ROOT / "data" / "enc_offset_audit.json").read_text(encoding="utf-8"))
    redacted = json.loads((REPO_ROOT / "data" / "redacted_targets.json").read_text(encoding="utf-8"))

    assert summary["unique_surveys"] == inv["summary"]["unique_surveys"] == 19
    assert summary["unique_bag_tiles"] == inv["summary"]["unique_bag_tiles"] == 38
    assert summary["total_valid_area_km2"] == inv["summary"]["total_valid_area_km2"] == 2731.99
    assert summary["enc_offset_min_m"] == enc["offset_range_m"][0] == 188.2
    assert summary["enc_offset_max_m"] == enc["offset_range_m"][1] == 662.0
    assert summary["enc_offset_median_m"] == 314.5
    assert summary["enc_omitted_lake_superior_count"] == enc["enc_omitted_lake_superior_count"] == 4
    assert summary["redacted_unidentified_target_count"] == 3
    assert summary["s004_benthos_dmax_db"] == 10.39
    assert summary["s004_benthos_zmax"] == 7.4
    assert summary["neg_control_dmax_max_db"] < 8.0

    # Schema enforcement on redacted targets
    forbidden_keys = {"lat", "lon", "latitude", "longitude", "utm_e", "utm_n", "easting", "northing"}
    for t in redacted["targets"]:
        assert t.get("coordinates") == "REDACTED"
        assert not (forbidden_keys & set(t.keys()))


def test_figures_exist_and_have_clean_metadata() -> None:
    """Verify required publication figures exist, open cleanly, and contain no coordinate metadata."""
    for name in ("shipwrecks_receipt_redacted.png", "enc_offset_audit_summary.png"):
        path = REPO_ROOT / "plots" / name
        assert path.is_file(), f"Missing required figure: {name}"
        with Image.open(path) as im:
            assert im.width >= 1200 and im.height >= 600
            meta_blob = " ".join(f"{k}={v}" for k, v in im.info.items())
            assert not REGION_COORD_RE.search(meta_blob), f"Coordinate metadata leak in {name}"


def test_strict_coordinate_redaction_and_privacy_across_repo() -> None:
    """Hard gate: zero precision study-region coordinates, local paths, or emails anywhere."""
    forbidden_misc = [
        "".join(["/", "Users", "/"]),
        "".join(["/", "Volumes", "/"]),
        "".join(["mh", "370"]),
    ]

    for path in sorted(REPO_ROOT.rglob("*")):
        if not path.is_file():
            continue
        rel = path.relative_to(REPO_ROOT).as_posix()
        if any(part in {".git", ".pytest_cache", "__pycache__"} for part in path.parts):
            continue

        raw = path.read_bytes()
        text = raw.decode("utf-8", errors="ignore")
        low = text.lower()

        if path.suffix.lower() not in {".png", ".jpg", ".jpeg", ".pdf"}:
            m = REGION_COORD_RE.search(text)
            assert m is None, f"CRITICAL: Study-region coordinate pattern '{m.group(0)}' in {rel}"
            for match in EMAIL_RE.findall(text):
                assert any(
                    ok in match.lower()
                    for ok in ("noreply@", "example.com", "example.org", "users.noreply.github.com")
                ), f"Email address leaked in {rel}: {match}"

        for tok in forbidden_misc:
            assert tok.lower() not in low, f"Privacy/scope token detected in {rel}"
