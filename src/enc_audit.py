"""Summary verification and aggregation for the NOAA NCEI seabed wreck & ENC-offset audit."""

from __future__ import annotations

import json
import statistics
from pathlib import Path
from typing import Any, Dict


DATA_DIR = Path(__file__).resolve().parent.parent / "data"


def load_json(name: str) -> Dict[str, Any]:
    with (DATA_DIR / name).open("r", encoding="utf-8") as fh:
        return json.load(fh)


def compute_audit_summary() -> Dict[str, Any]:
    """Recompute all aggregate inventory, ENC-offset, and backscatter metrics from data/."""
    inv = load_json("survey_inventory.json")
    enc = load_json("enc_offset_audit.json")
    redacted = load_json("redacted_targets.json")
    bs = load_json("backscatter_calibration.json")

    tiles = inv["tiles"]
    unique_surveys = sorted({t["survey_id"] for t in tiles})
    total_area_km2 = round(sum(float(t["valid_area_km2"]) for t in tiles), 2)

    records = enc["records"]
    offsets = [r["nearest_enc_m"] for r in records if r["category"] == "ENC_OFFSET"]
    omitted = [r for r in records if r["category"] == "ENC_OMITTED"]
    omitted_superior = [r for r in omitted if "Lake Superior" in r["region"]]

    pos_steel_dmax = [
        r["core_dmax_db"] for r in bs["records"] if r["category"] == "POS_STEEL_CONTROL"
    ]
    neg_ctrl_dmax = [
        r["core_dmax_db"] for r in bs["records"] if r["category"] == "NEG_NATURAL_CONTROL"
    ]
    s004_benthos = [
        r
        for r in bs["records"]
        if r["target_id"] == "H13428_4m_S004" and r["mosaic"] == "Benthos"
    ][0]

    return {
        "unique_surveys": len(unique_surveys),
        "unique_bag_tiles": len(tiles),
        "total_valid_area_km2": total_area_km2,
        "enc_offset_count": len(offsets),
        "enc_offset_min_m": min(offsets),
        "enc_offset_max_m": max(offsets),
        "enc_offset_median_m": round(statistics.median(offsets), 1),
        "enc_omitted_total_count": len(omitted),
        "enc_omitted_lake_superior_count": len(omitted_superior),
        "redacted_unidentified_target_count": len(redacted["targets"]),
        "s004_benthos_dmax_db": s004_benthos["core_dmax_db"],
        "s004_benthos_zmax": s004_benthos["core_zmax"],
        "pos_steel_dmax_range_db": [min(pos_steel_dmax), max(pos_steel_dmax)],
        "neg_control_dmax_max_db": max(neg_ctrl_dmax),
    }


def main() -> None:
    summary = compute_audit_summary()
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
