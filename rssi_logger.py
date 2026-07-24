#!/usr/bin/env python3
"""
rssi_logger.py — Continuously sample RSSI from your WiFi router on macOS
and write the readings to a CSV file.

Usage (must run with sudo):
    sudo python3 rssi_logger.py
    sudo python3 rssi_logger.py --output data/baseline_empty.csv --duration 180
    sudo python3 rssi_logger.py --output data/baseline_occupied.csv --duration 180
"""

import subprocess
import re
import time
import csv
import argparse
import sys
from datetime import datetime


# ─── RSSI extraction ────────────────────────────────────────────────────────

def get_rssi_wdutil() -> int | None:
    """Primary method: parse RSSI from `sudo wdutil info` (macOS 12+)."""
    try:
        result = subprocess.run(
            ["wdutil", "info"],
            capture_output=True, text=True, timeout=5
        )
        match = re.search(r"RSSI\s*:\s*(-?\d+)", result.stdout)
        if match:
            return int(match.group(1))
    except Exception:
        pass
    return None


def get_rssi_system_profiler() -> int | None:
    """Fallback method: parse RSSI from system_profiler (slower, ~2s per call)."""
    try:
        result = subprocess.run(
            ["system_profiler", "SPAirPortDataType"],
            capture_output=True, text=True, timeout=10
        )
        # Looks for: "Signal / Noise: -55 dBm / -90 dBm"
        match = re.search(r"Signal\s*/\s*Noise:\s*(-?\d+)\s*dBm", result.stdout)
        if match:
            return int(match.group(1))
    except Exception:
        pass
    return None


def get_rssi() -> int | None:
    """Try wdutil first, fall back to system_profiler."""
    rssi = get_rssi_wdutil()
    if rssi is not None:
        return rssi
    return get_rssi_system_profiler()


# ─── Logger ─────────────────────────────────────────────────────────────────

def log_rssi(output: str, duration: int, interval: float) -> None:
    """
    Continuously read RSSI and append rows to a CSV file.

    Args:
        output:   Path to output CSV file.
        duration: Total logging duration in seconds.
        interval: Time between readings in seconds.
    """
    print(f"\n📡 WiFi RSSI Logger")
    print(f"   Output  : {output}")
    print(f"   Duration: {duration}s  |  Interval: {interval}s")
    print(f"   Started : {datetime.now().strftime('%H:%M:%S')}")
    print("─" * 40)

    # Quick sanity check — make sure we can get at least one reading
    test = get_rssi()
    if test is None:
        print("❌ ERROR: Could not read RSSI. Make sure you ran this with sudo.")
        print("   Try: sudo wdutil info   — and confirm it shows an RSSI line.")
        sys.exit(1)
    print(f"✅ RSSI readable — first reading: {test} dBm\n")

    readings = 0
    errors = 0

    with open(output, "w", newline="") as f:   # "w" always overwrites cleanly
        writer = csv.writer(f)
        writer.writerow(["timestamp", "rssi_dbm"])

        start = time.time()
        while time.time() - start < duration:
            rssi = get_rssi()
            ts = datetime.now().strftime("%H:%M:%S.%f")[:-3]  # HH:MM:SS.mmm
            elapsed = int(time.time() - start)

            if rssi is not None:
                writer.writerow([ts, rssi])
                f.flush()
                readings += 1
                # Simple signal strength bar
                bar_len = max(0, min(30, (rssi + 90) * 2))  # -90→0, -45→90 dBm
                bar = "█" * bar_len + "░" * (30 - bar_len)
                print(f"[{elapsed:4d}s] {ts}  RSSI: {rssi:4d} dBm  [{bar}]")
            else:
                errors += 1
                print(f"[{elapsed:4d}s] {ts}  ⚠️  No reading")

            time.sleep(interval)

    print("\n" + "─" * 40)
    print(f"✅ Done. {readings} readings saved to {output}  ({errors} errors)")


# ─── CLI ────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Log WiFi RSSI on macOS")
    parser.add_argument(
        "--output", "-o",
        default="data/rssi_log.csv",
        help="Output CSV file path (default: data/rssi_log.csv)"
    )
    parser.add_argument(
        "--duration", "-d",
        type=int, default=180,
        help="Logging duration in seconds (default: 180)"
    )
    parser.add_argument(
        "--interval", "-i",
        type=float, default=1.0,
        help="Seconds between readings (default: 1.0)"
    )
    args = parser.parse_args()
    log_rssi(args.output, args.duration, args.interval)
