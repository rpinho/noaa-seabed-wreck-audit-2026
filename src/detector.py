"""Slope-invariant multibeam BAG shipwreck anomaly detector and geodesy utilities.

Implements the calibrated two-stage seabed anomaly pipeline used across 38 public
NOAA NCEI Bathymetric Attributed Grid (BAG) tiles (0.5 m - 8.0 m resolution):
  1. NaN-aware normalized Gaussian background subtraction (slope-invariant).
  2. Native-resolution two-pass robust annular plane detrending, oriented PCA hull
     morphology, perimeter edge-slope, and 4-quadrant isolation filtering.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import List, Optional, Tuple

import numpy as np
from scipy import ndimage


@dataclass(frozen=True)
class DetectorConfig:
    """Calibrated physical gates for shipwreck hull detection in gridded multibeam."""

    bg_sigma_m: float = 28.0
    seed_resid_m: float = 0.75
    min_prominence_m: float = 1.5
    min_length_m: float = 15.0
    max_length_m: float = 160.0
    min_aspect_ratio: float = 1.9
    max_aspect_ratio: float = 9.0
    min_edge_slope_deg: float = 12.0
    max_surround_mad_m: float = 0.35
    min_isolation_snr: float = 7.5
    max_peak_depth_m: float = -1.5
    annulus_r_in_m: float = 16.0
    annulus_r_out_m: float = 48.0
    min_annulus_valid_frac: float = 0.45
    min_quadrant_isolation: float = 0.45


@dataclass(frozen=True)
class DetectedAnomaly:
    """Morphological and local-relief metrics for a detected seabed anomaly."""

    row_idx: float
    col_idx: float
    peak_depth_m: float
    ambient_depth_m: float
    prominence_m: float
    surround_mad_m: float
    isolation_snr: float
    length_m: float
    width_m: float
    aspect_ratio: float
    heading_deg: float
    edge_slope_p90_deg: float
    quadrant_isolation: float
    footprint_area_m2: float


def haversine_m(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Return great-circle distance in meters between two WGS84 points."""
    r_earth = 6371008.8
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlam = math.radians(lon2 - lon1)
    a = (
        math.sin(dphi / 2.0) ** 2
        + math.cos(phi1) * math.cos(phi2) * math.sin(dlam / 2.0) ** 2
    )
    return 2.0 * r_earth * math.asin(min(1.0, math.sqrt(a)))


def normalized_gaussian_residual(
    elevation_m: np.ndarray, dx_m: float, sigma_m: float
) -> np.ndarray:
    """Compute NaN-aware normalized Gaussian residual z - G(z*M)/G(M)."""
    valid = np.isfinite(elevation_m)
    z0 = np.where(valid, elevation_m, 0.0).astype(np.float64)
    m0 = valid.astype(np.float64)
    sigma_px = max(1.0, sigma_m / max(dx_m, 0.1))
    num = ndimage.gaussian_filter(z0, sigma=sigma_px, mode="nearest")
    den = ndimage.gaussian_filter(m0, sigma=sigma_px, mode="nearest")
    bg = np.where(den > 1e-6, num / np.maximum(den, 1e-6), np.nan)
    resid = np.where(valid, elevation_m - bg, np.nan)
    return resid


def fit_robust_plane(
    xs: np.ndarray, ys: np.ndarray, zs: np.ndarray
) -> Tuple[np.ndarray, float]:
    """Two-pass IRLS/MAD-clipped linear plane fit z = a*x + b*y + c."""
    A = np.column_stack([xs, ys, np.ones_like(xs)])
    coef, _, _, _ = np.linalg.lstsq(A, zs, rcond=None)
    pred = A @ coef
    err = zs - pred
    mad = float(np.median(np.abs(err - np.median(err))))
    sigma = max(1.4826 * mad, 0.05)
    inliers = np.abs(err) <= 3.0 * sigma
    if np.count_nonzero(inliers) >= 12:
        coef, _, _, _ = np.linalg.lstsq(A[inliers], zs[inliers], rcond=None)
        err = zs[inliers] - (A[inliers] @ coef)
        mad = float(np.median(np.abs(err - np.median(err))))
    return coef, mad


def _pca_hull_dimensions(
    rows: np.ndarray, cols: np.ndarray, dx_m: float
) -> Tuple[float, float, float]:
    """Compute oriented hull length (m), width (m), and compass heading (deg)."""
    pts = np.column_stack([cols * dx_m, -rows * dx_m]).astype(np.float64)
    centered = pts - pts.mean(axis=0, keepdims=True)
    if len(pts) < 3:
        return dx_m, dx_m, 0.0
    cov = np.cov(centered, rowvar=False)
    eigvals, eigvecs = np.linalg.eigh(cov)
    major = eigvecs[:, 1]
    minor = eigvecs[:, 0]
    proj_maj = centered @ major
    proj_min = centered @ minor
    length_m = float(np.ptp(proj_maj) + dx_m)
    width_m = float(max(np.ptp(proj_min) + dx_m, dx_m))
    # Compass heading clockwise from North (0..180 deg)
    heading_deg = float((math.degrees(math.atan2(major[0], major[1])) + 180.0) % 180.0)
    return length_m, width_m, heading_deg


def detect_anomalies(
    elevation_m: np.ndarray,
    dx_m: float,
    config: Optional[DetectorConfig] = None,
) -> List[DetectedAnomaly]:
    """Detect calibrated shipwreck-like positive relief anomalies in a bathymetric grid."""
    cfg = config or DetectorConfig()
    resid = normalized_gaussian_residual(elevation_m, dx_m=dx_m, sigma_m=cfg.bg_sigma_m)
    seeds = np.isfinite(resid) & (resid >= cfg.seed_resid_m)
    labeled, n_comp = ndimage.label(seeds, structure=np.ones((3, 3), dtype=int))
    if n_comp == 0:
        return []

    gy, gx = np.gradient(np.where(np.isfinite(elevation_m), elevation_m, 0.0), dx_m)
    slope_deg = np.degrees(np.arctan(np.hypot(gx, gy)))
    ny, nx = elevation_m.shape
    results: List[DetectedAnomaly] = []

    for comp_id in range(1, n_comp + 1):
        mask = labeled == comp_id
        rows, cols = np.nonzero(mask)
        if len(rows) < 3:
            continue

        peak_local_idx = int(np.nanargmax(resid[rows, cols]))
        pr, pc = int(rows[peak_local_idx]), int(cols[peak_local_idx])
        peak_depth = float(elevation_m[pr, pc])
        if peak_depth > cfg.max_peak_depth_m:
            continue

        length_m, width_m, heading_deg = _pca_hull_dimensions(rows, cols, dx_m)
        aspect_ratio = length_m / max(width_m, 0.1)
        if not (cfg.min_length_m <= length_m <= cfg.max_length_m):
            continue
        if not (cfg.min_aspect_ratio <= aspect_ratio <= cfg.max_aspect_ratio):
            continue

        r_out_px = int(math.ceil(cfg.annulus_r_out_m / dx_m))
        r0, r1 = max(0, pr - r_out_px), min(ny, pr + r_out_px + 1)
        c0, c1 = max(0, pc - r_out_px), min(nx, pc + r_out_px + 1)
        sub_z = elevation_m[r0:r1, c0:c1]
        sub_mask = mask[r0:r1, c0:c1]

        yy, xx = np.mgrid[r0:r1, c0:c1]
        dy_m = (yy - pr) * dx_m
        dx_grid_m = (xx - pc) * dx_m
        dist_m = np.hypot(dx_grid_m, dy_m)

        annulus = (
            (dist_m >= cfg.annulus_r_in_m)
            & (dist_m <= cfg.annulus_r_out_m)
            & (~sub_mask)
        )
        n_ann = int(np.count_nonzero(annulus))
        if n_ann < 16:
            continue
        valid_ann = annulus & np.isfinite(sub_z)
        if np.count_nonzero(valid_ann) / float(n_ann) < cfg.min_annulus_valid_frac:
            continue

        coef, mad_m = fit_robust_plane(
            dx_grid_m[valid_ann], dy_m[valid_ann], sub_z[valid_ann]
        )
        if mad_m > cfg.max_surround_mad_m:
            continue

        # Plane value at peak (dx=0, dy=0) is coef[2]
        ambient_depth = float(coef[2])
        prominence_m = peak_depth - ambient_depth
        if prominence_m < cfg.min_prominence_m:
            continue

        snr = prominence_m / max(mad_m, 0.05)
        if snr < cfg.min_isolation_snr:
            continue

        # 4-quadrant isolation check in outer ring
        detrended_sub = sub_z - (coef[0] * dx_grid_m + coef[1] * dy_m + coef[2])
        quad_medians = []
        for qmask in (
            valid_ann & (dy_m >= 0) & (dx_grid_m >= 0),
            valid_ann & (dy_m >= 0) & (dx_grid_m < 0),
            valid_ann & (dy_m < 0) & (dx_grid_m >= 0),
            valid_ann & (dy_m < 0) & (dx_grid_m < 0),
        ):
            if np.any(qmask):
                quad_medians.append(float(np.median(detrended_sub[qmask])))
        if len(quad_medians) < 4:
            continue
        quad_iso = min((prominence_m - qm) / max(prominence_m, 1e-6) for qm in quad_medians)
        if quad_iso < cfg.min_quadrant_isolation:
            continue

        # 90th-percentile perimeter edge slope
        eroded = ndimage.binary_erosion(mask)
        perim = mask & (~eroded)
        if not np.any(perim):
            perim = mask
        edge_slope_p90 = float(np.nanpercentile(slope_deg[perim], 90.0))
        if edge_slope_p90 < cfg.min_edge_slope_deg:
            continue

        results.append(
            DetectedAnomaly(
                row_idx=float(np.mean(rows)),
                col_idx=float(np.mean(cols)),
                peak_depth_m=round(peak_depth, 3),
                ambient_depth_m=round(ambient_depth, 3),
                prominence_m=round(prominence_m, 3),
                surround_mad_m=round(mad_m, 4),
                isolation_snr=round(snr, 2),
                length_m=round(length_m, 2),
                width_m=round(width_m, 2),
                aspect_ratio=round(aspect_ratio, 2),
                heading_deg=round(heading_deg, 1),
                edge_slope_p90_deg=round(edge_slope_p90, 2),
                quadrant_isolation=round(quad_iso, 3),
                footprint_area_m2=round(float(len(rows)) * dx_m * dx_m, 1),
            )
        )

    results.sort(key=lambda x: x.prominence_m, reverse=True)
    return results
