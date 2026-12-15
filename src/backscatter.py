"""Relative-annulus 300 kHz multibeam acoustic backscatter (MBAB) calibration.

Computes vessel-independent backscatter contrast (dB and robust z-score) and
near-field acoustic shadow metrics relative to each target's local flat-sand
annulus, removing inter-vessel calibration offsets (e.g., R/V Benthos vs.
R/V Substantial in NOAA survey H13428).
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

import numpy as np


@dataclass(frozen=True)
class BackscatterMetrics:
    """Relative backscatter contrast and shadow summary for a seabed target."""

    bg_med_db: float
    bg_sigma_db: float
    core_dp90_db: float
    core_zp90: float
    core_dmax_db: float
    core_zmax: float
    on_hull_dmean_db: Optional[float]
    on_hull_zmean: Optional[float]
    shadow_p02_db: float
    shadow_min_db: float
    has_bright_return: bool
    has_acoustic_shadow: bool


def evaluate_backscatter_patch(
    backscatter_db: np.ndarray,
    dx_m: float,
    hull_relief_mask: Optional[np.ndarray] = None,
    r_core_m: float = 25.0,
    r_ann_in_m: float = 45.0,
    r_ann_out_m: float = 95.0,
) -> BackscatterMetrics:
    """Compute local-annulus backscatter contrast and shadow flags on a centered patch."""
    ny, nx = backscatter_db.shape
    cy, cx = (ny - 1) / 2.0, (nx - 1) / 2.0
    yy, xx = np.mgrid[0:ny, 0:nx]
    dist_m = np.hypot((xx - cx) * dx_m, (yy - cy) * dx_m)

    valid = np.isfinite(backscatter_db)
    ann_vals = backscatter_db[valid & (dist_m >= r_ann_in_m) & (dist_m <= r_ann_out_m)]
    if ann_vals.size < 10:
        raise ValueError("Insufficient valid pixels in background annulus.")

    bg_med = float(np.median(ann_vals))
    bg_mad = float(np.median(np.abs(ann_vals - bg_med)))
    bg_sigma = max(1.4826 * bg_mad, 0.10)

    core_vals = backscatter_db[valid & (dist_m <= r_core_m)]
    if core_vals.size == 0:
        raise ValueError("No valid pixels inside core radius.")
    core_dp90 = float(np.percentile(core_vals, 90.0) - bg_med)
    core_dmax = float(np.max(core_vals) - bg_med)
    core_zp90 = core_dp90 / bg_sigma
    core_zmax = core_dmax / bg_sigma

    on_hull_dmean: Optional[float] = None
    on_hull_zmean: Optional[float] = None
    if hull_relief_mask is not None:
        hm = valid & hull_relief_mask & (dist_m <= r_core_m)
        if np.any(hm):
            on_hull_dmean = float(np.mean(backscatter_db[hm]) - bg_med)
            on_hull_zmean = on_hull_dmean / bg_sigma

    shad_vals = backscatter_db[valid & (dist_m <= r_core_m + 20.0)]
    shadow_p02 = float(np.percentile(shad_vals, 2.0) - bg_med)
    shadow_min = float(np.min(shad_vals) - bg_med)
    z_shad_p02 = shadow_p02 / bg_sigma
    z_shad_min = shadow_min / bg_sigma

    has_bright = (core_dmax >= 8.0 and core_zmax >= 3.5) or (
        core_dp90 >= 5.0 and core_zp90 >= 2.5
    )
    has_shadow = (shadow_p02 <= -3.0 and z_shad_p02 <= -1.8) or (
        shadow_min <= -6.0 and z_shad_min <= -2.8
    )

    return BackscatterMetrics(
        bg_med_db=round(bg_med, 2),
        bg_sigma_db=round(bg_sigma, 2),
        core_dp90_db=round(core_dp90, 2),
        core_zp90=round(core_zp90, 2),
        core_dmax_db=round(core_dmax, 2),
        core_zmax=round(core_zmax, 2),
        on_hull_dmean_db=round(on_hull_dmean, 2) if on_hull_dmean is not None else None,
        on_hull_zmean=round(on_hull_zmean, 2) if on_hull_zmean is not None else None,
        shadow_p02_db=round(shadow_p02, 2),
        shadow_min_db=round(shadow_min, 2),
        has_bright_return=has_bright,
        has_acoustic_shadow=has_shadow,
    )
