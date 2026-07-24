#!/usr/bin/env python3
"""
calibrate.py — Analyze baseline CSV files to compute a presence detection threshold.

Usage:
    python3 calibrate.py
    python3 calibrate.py --empty data/baseline_empty.csv --occupied data/baseline_occupied.csv

Outputs:
    threshold.json   — saved threshold value for use in live_detect.py
"""

import json
import argparse
import sys
from pathlib import Path

import pandas as pd
import numpy as np


# ─── Analysis ───────────────────────────────────────────────────────────────

def load_and_analyze(filepath: str, label: str, window: int = 10) -> dict:
    """Load a CSV and compute rolling std dev statistics."""
    path = Path(filepath)
    if not path.exists():
        print(f"❌ File not found: {filepath}")
        sys.exit(1)

    df = pd.read_csv(filepath, names=["timestamp", "rssi_dbm"], skiprows=1)
    df["rssi_dbm"] = pd.to_numeric(df["rssi_dbm"], errors="coerce")
    df.dropna(subset=["rssi_dbm"], inplace=True)

    df["rolling_std"] = df["rssi_dbm"].rolling(window=window).std()
    df.dropna(subset=["rolling_std"], inplace=True)

    stats = {
        "label": label,
        "samples": len(df),
        "rssi_mean": round(df["rssi_dbm"].mean(), 2),
        "rssi_std": round(df["rssi_dbm"].std(), 2),
        "rssi_min": int(df["rssi_dbm"].min()),
        "rssi_max": int(df["rssi_dbm"].max()),
        "rolling_std_mean": round(df["rolling_std"].mean(), 4),
        "rolling_std_median": round(df["rolling_std"].median(), 4),
        "rolling_std_p75": round(df["rolling_std"].quantile(0.75), 4),
        "rolling_std_p95": round(df["rolling_std"].quantile(0.95), 4),
    }
    return stats, df


def print_stats(stats: dict) -> None:
    label = stats["label"].upper()
    print(f"\n  {'─'*36}")
    print(f"  📊 {label} ROOM")
    print(f"  {'─'*36}")
    print(f"  Samples         : {stats['samples']}")
    print(f"  RSSI mean       : {stats['rssi_mean']} dBm")
    print(f"  RSSI range      : {stats['rssi_min']} → {stats['rssi_max']} dBm")
    print(f"  Rolling std mean: {stats['rolling_std_mean']}")
    print(f"  Rolling std med : {stats['rolling_std_median']}")
    print(f"  Rolling std p75 : {stats['rolling_std_p75']}")
    print(f"  Rolling std p95 : {stats['rolling_std_p95']}")


def compute_threshold(empty_stats: dict, occupied_stats: dict) -> float:
    """
    Compute detection threshold as midpoint between the mean rolling std devs
    of the empty and occupied baselines.
    """
    return round(
        (empty_stats["rolling_std_mean"] + occupied_stats["rolling_std_mean"]) / 2, 4
    )


# ─── Visualise (ASCII sparklines) ───────────────────────────────────────────

SPARK_CHARS = "▁▂▃▄▅▆▇█"

def sparkline(series: pd.Series, width: int = 60) -> str:
    """Downsample series to `width` chars and render as sparkline."""
    vals = series.dropna().values
    if len(vals) == 0:
        return ""
    # Downsample
    idx = np.linspace(0, len(vals) - 1, width).astype(int)
    vals = vals[idx]
    mn, mx = vals.min(), vals.max()
    if mx == mn:
        return SPARK_CHARS[0] * width
    norm = (vals - mn) / (mx - mn)
    return "".join(SPARK_CHARS[int(v * (len(SPARK_CHARS) - 1))] for v in norm)


# ─── Main ────────────────────────────────────────────────────────────────────

def main(empty_file: str, occupied_file: str, window: int, out: str) -> None:
    print("\n🔬 WiFi Presence Detection — Calibration")
    print("=" * 42)

    empty_stats, empty_df = load_and_analyze(empty_file, "empty", window)
    occupied_stats, occupied_df = load_and_analyze(occupied_file, "occupied", window)

    print_stats(empty_stats)
    print_stats(occupied_stats)

    threshold = compute_threshold(empty_stats, occupied_stats)

    print(f"\n  {'─'*36}")
    print(f"  🎯 DETECTION THRESHOLD")
    print(f"  {'─'*36}")
    print(f"  Midpoint threshold  : {threshold}")

    # Evaluate separability
    gap = occupied_stats["rolling_std_mean"] - empty_stats["rolling_std_mean"]
    if gap < 0.3:
        print(f"\n  ⚠️  WARNING: The gap between empty ({empty_stats['rolling_std_mean']}) and")
        print(f"     occupied ({occupied_stats['rolling_std_mean']}) is small ({gap:.3f}).")
        print(f"     Try collecting more data or ensure the room was clearly different.")
    else:
        print(f"\n  ✅ Good separation! Gap: {gap:.3f} — detection should work reliably.")

    # Sparklines
    print(f"\n  RSSI rolling std over time:")
    print(f"  Empty   : {sparkline(empty_df['rolling_std'])}")
    print(f"  Occupied: {sparkline(occupied_df['rolling_std'])}")

    # Save threshold
    config = {
        "threshold": threshold,
        "window": window,
        "empty_rolling_std_mean": empty_stats["rolling_std_mean"],
        "occupied_rolling_std_mean": occupied_stats["rolling_std_mean"],
        "gap": round(gap, 4),
    }
    with open(out, "w") as f:
        json.dump(config, f, indent=2)
    print(f"\n  💾 Threshold saved to: {out}")
    print(f"     Run: sudo python3 live_detect.py\n")


# ─── CLI ────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Calibrate WiFi presence detection threshold")
    parser.add_argument("--empty", default="data/baseline_empty.csv")
    parser.add_argument("--occupied", default="data/baseline_occupied.csv")
    parser.add_argument("--window", type=int, default=10,
                        help="Rolling window size in samples (default: 10)")
    parser.add_argument("--out", default="threshold.json",
                        help="Output path for threshold config (default: threshold.json)")
    args = parser.parse_args()
    main(args.empty, args.occupied, args.window, args.out)
