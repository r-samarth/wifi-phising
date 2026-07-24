"""
rssi_logger.py (Windows) — Sample WiFi RSSI using netsh and write to CSV.

Usage (run in Command Prompt or PowerShell as Administrator):
    python rssi_logger.py
    python rssi_logger.py --output data\\baseline_empty.csv --duration 120
    python rssi_logger.py --output data\\baseline_occupied.csv --duration 120
"""

import subprocess
import re
import time
import csv
import argparse
import sys
from datetime import datetime


# ─── RSSI extraction ────────────────────────────────────────────────────────

def get_signal_percent() -> int | None:
    """Read WiFi signal percentage (0–100) from netsh on Windows."""
    try:
        result = subprocess.run(
            ["netsh", "wlan", "show", "interfaces"],
            capture_output=True, text=True, timeout=5
        )
        match = re.search(r"Signal\s*:\s*(\d+)%", result.stdout)
        if match:
            return int(match.group(1))
    except Exception:
        pass
    return None


def percent_to_dbm(pct: int) -> float:
    """Convert Windows signal % to approximate dBm value.
    Formula: dBm = (pct / 2) - 100
    Examples: 100% → -50 dBm, 50% → -75 dBm, 0% → -100 dBm
    """
    return (pct / 2) - 100


def get_rssi() -> float | None:
    """Return RSSI in dBm equivalent (converted from Windows signal %)."""
    pct = get_signal_percent()
    if pct is not None:
        return percent_to_dbm(pct)
    return None


# ─── Logger ─────────────────────────────────────────────────────────────────

def log_rssi(output: str, duration: int, interval: float) -> None:
    print(f"\n📡 WiFi RSSI Logger (Windows)")
    print(f"   Output  : {output}")
    print(f"   Duration: {duration}s  |  Interval: {interval}s")
    print(f"   Started : {datetime.now().strftime('%H:%M:%S')}")
    print("─" * 45)

    # Sanity check
    test = get_rssi()
    if test is None:
        print("❌ ERROR: Could not read WiFi signal.")
        print("   Make sure your laptop is connected to WiFi.")
        print("   Test manually: netsh wlan show interfaces")
        sys.exit(1)
    print(f"✅ Signal readable — first reading: {test:.1f} dBm\n")

    readings = 0
    errors = 0

    with open(output, "w", newline="") as f:  # "w" always overwrites cleanly
        writer = csv.writer(f)
        writer.writerow(["timestamp", "rssi_dbm"])

        start = time.time()
        while time.time() - start < duration:
            rssi = get_rssi()
            ts = datetime.now().strftime("%H:%M:%S.%f")[:-3]
            elapsed = int(time.time() - start)

            if rssi is not None:
                writer.writerow([ts, round(rssi, 1)])
                f.flush()
                readings += 1
                bar_len = max(0, min(30, int((rssi + 90) / 60 * 30)))
                bar = "█" * bar_len + "░" * (30 - bar_len)
                print(f"[{elapsed:4d}s] {ts}  RSSI: {rssi:6.1f} dBm  [{bar}]")
            else:
                errors += 1
                print(f"[{elapsed:4d}s] {ts}  ⚠️  No reading")

            time.sleep(interval)

    print("\n" + "─" * 45)
    print(f"✅ Done. {readings} readings saved to {output}  ({errors} errors)")


# ─── CLI ────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Log WiFi RSSI on Windows")
    parser.add_argument("--output", "-o", default="data\\rssi_log.csv")
    parser.add_argument("--duration", "-d", type=int, default=180)
    parser.add_argument("--interval", "-i", type=float, default=1.0)
    args = parser.parse_args()
    log_rssi(args.output, args.duration, args.interval)
