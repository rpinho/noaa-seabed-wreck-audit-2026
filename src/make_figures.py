"""Generate publication-grade ENC-offset and 300 kHz backscatter calibration figure.

Reads strictly from data/enc_offset_audit.json and data/backscatter_calibration.json
and writes plots/enc_offset_audit_summary.png with zero redacted coordinates.
"""

from __future__ import annotations

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np


ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
PLOTS_DIR = ROOT / "plots"


def make_enc_offset_figure() -> Path:
    enc = json.loads((DATA_DIR / "enc_offset_audit.json").read_text(encoding="utf-8"))
    bs = json.loads((DATA_DIR / "backscatter_calibration.json").read_text(encoding="utf-8"))

    offsets = [r for r in enc["records"] if r["category"] == "ENC_OFFSET"]
    omitted = [r for r in enc["records"] if r["category"] == "ENC_OMITTED"]
    offsets.sort(key=lambda r: r["nearest_enc_m"])
    omitted.sort(key=lambda r: r["nearest_enc_m"])

    plt.rcParams.update(
        {
            "figure.facecolor": "#0B1220",
            "axes.facecolor": "#111A2E",
            "axes.edgecolor": "#334155",
            "axes.labelcolor": "#E2E8F0",
            "xtick.color": "#CBD5E1",
            "ytick.color": "#CBD5E1",
            "text.color": "#F8FAFC",
            "grid.color": "#1E293B",
            "font.size": 9.5,
        }
    )

    fig, (ax1, ax2) = plt.subplots(
        1, 2, figsize=(15.0, 6.8), gridspec_kw={"width_ratios": [1.25, 1.0]}
    )

    # Panel A: ENC symbol positional offsets & ENC omissions (log-scale distance to nearest ENC wreck)
    all_rows = offsets + omitted
    labels = [r["vessel_name"].replace(" (H13252_200cm_C003)", "") for r in all_rows]
    dists = [r["nearest_enc_m"] for r in all_rows]
    colors = [
        "#38BDF8" if r["category"] == "ENC_OFFSET" else "#F59E0B" for r in all_rows
    ]
    y_pos = np.arange(len(all_rows))

    bars = ax1.barh(y_pos, dists, color=colors, height=0.68, edgecolor="#0F172A")
    ax1.set_xscale("log")
    ax1.set_yticks(y_pos)
    ax1.set_yticklabels(labels, fontsize=8.8)
    ax1.set_xlabel("Distance from Multibeam Hull to Nearest NOAA ENC Wreck (m, log scale)")
    ax1.set_title(
        "A. NOAA ENC Symbol Offsets (188–662 m) & Omissions (2.9–7.8 km)",
        fontsize=11,
        fontweight="bold",
        pad=10,
    )
    ax1.axvline(200, color="#94A3B8", linestyle="--", linewidth=1.0, alpha=0.8)
    ax1.annotate(
        "200 m strict\nENC buffer",
        xy=(200, 3.5),
        xytext=(105, 5.2),
        arrowprops={"arrowstyle": "->", "color": "#94A3B8", "lw": 0.9},
        color="#CBD5E1",
        fontsize=7.8,
        bbox={"boxstyle": "round,pad=0.25", "facecolor": "#0F172A", "edgecolor": "#334155", "alpha": 0.9},
    )
    ax1.set_xlim(100, 18000)
    ax1.grid(axis="x", linestyle=":", alpha=0.7)

    for bar, d in zip(bars, dists):
        label_txt = f"{d:,.0f} m" if d >= 1000 else f"{d:.0f} m"
        ax1.text(
            d * 1.08,
            bar.get_y() + bar.get_height() / 2.0,
            label_txt,
            va="center",
            ha="left",
            fontsize=8.2,
            color="#F8FAFC",
        )

    from matplotlib.patches import Patch

    ax1.legend(
        handles=[
            Patch(facecolor="#38BDF8", label="ENC Symbol Offset (188–662 m)"),
            Patch(facecolor="#F59E0B", label="Omitted from NOAA ENC Direct (2.9–7.8 km)"),
        ],
        loc="lower right",
        frameon=True,
        facecolor="#0F172A",
        edgecolor="#334155",
        fontsize=8.3,
    )

    # Panel B: 300 kHz Backscatter Calibration (H13428 Key West)
    cat_style = {
        "UNIDENTIFIED_WRECK": ("#F43F5E", "D", 95, "Unidentified Wreck (H13428_4m_S004)"),
        "POS_STEEL_CONTROL": ("#38BDF8", "o", 70, "Known Steel Shipwreck Control"),
        "NEG_NATURAL_CONTROL": ("#94A3B8", "s", 70, "Natural Carbonate / Sand Control"),
    }
    plotted_cats = set()
    for rec in bs["records"]:
        cat = rec["category"]
        col, mk, sz, leg = cat_style[cat]
        lbl = leg if cat not in plotted_cats else None
        plotted_cats.add(cat)
        ax2.scatter(
            rec["core_dmax_db"],
            rec["core_zmax"],
            c=col,
            marker=mk,
            s=sz,
            edgecolors="#F8FAFC",
            linewidths=0.7,
            label=lbl,
            zorder=4,
        )

    # Annotate key points cleanly
    ax2.annotate(
        "H13428_4m_S004\n(Benthos: +10.4 dB, +7.4σ)",
        xy=(10.39, 7.4),
        xytext=(11.6, 8.35),
        arrowprops={"arrowstyle": "->", "color": "#F43F5E", "lw": 1.1},
        fontsize=8.2,
        color="#FDA4AF",
        fontweight="bold",
    )
    ax2.annotate(
        "Natural Reef\n(A004: +6.6 dB,\n+2.4σ)",
        xy=(6.62, 2.4),
        xytext=(5.7, 0.85),
        arrowprops={"arrowstyle": "->", "color": "#94A3B8", "lw": 1.0},
        fontsize=7.8,
        color="#CBD5E1",
    )

    ax2.axvline(8.0, color="#F59E0B", linestyle="--", linewidth=1.0, alpha=0.8)
    ax2.axhline(3.5, color="#F59E0B", linestyle="--", linewidth=1.0, alpha=0.8)
    ax2.text(
        8.25,
        9.4,
        "Calibrated steel-return gate\n(dMax ≥ +8 dB & zMax ≥ +3.5σ)",
        fontsize=8.0,
        color="#FCD34D",
    )
    ax2.set_xlabel("Core Peak 300 kHz Backscatter Contrast ΔMax (dB vs. Local Sand)")
    ax2.set_ylabel("Robust Backscatter SNR (zMax, σ)")
    ax2.set_title(
        "B. NOAA H13428 300 kHz Backscatter Calibration",
        fontsize=11,
        fontweight="bold",
        pad=10,
    )
    ax2.set_xlim(5.5, 19.5)
    ax2.set_ylim(0.5, 10.6)
    ax2.grid(True, linestyle=":", alpha=0.7)
    ax2.legend(
        loc="lower right",
        frameon=True,
        facecolor="#0F172A",
        edgecolor="#334155",
        fontsize=8.1,
    )

    fig.suptitle(
        "NOAA NCEI Multibeam Shipwreck & ENC-Offset Audit (38 BAG Tiles · 2,732 km² · Coordinates Redacted)",
        fontsize=12.5,
        fontweight="bold",
        y=0.98,
    )
    fig.tight_layout(rect=[0, 0, 1, 0.94])

    PLOTS_DIR.mkdir(parents=True, exist_ok=True)
    out_path = PLOTS_DIR / "enc_offset_audit_summary.png"
    fig.savefig(out_path, dpi=150)
    plt.close(fig)
    return out_path


if __name__ == "__main__":
    p = make_enc_offset_figure()
    print(f"Wrote {p}")
