"""
live_detect.py (Windows) — Real-time WiFi presence detection dashboard.

Usage (Command Prompt or PowerShell):
    python live_detect.py
    python live_detect.py --threshold 1.5   (manual override)
"""

import subprocess
import re
import time
import json
import argparse
import sys
import collections
from datetime import datetime
from pathlib import Path

import numpy as np
import pandas as pd
from rich.console import Console
from rich.layout import Layout
from rich.live import Live
from rich.panel import Panel
from rich.table import Table
from rich.text import Text
from rich import box


# ─── RSSI extraction (Windows) ──────────────────────────────────────────────

def get_signal_percent() -> int | None:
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


def get_rssi() -> float | None:
    pct = get_signal_percent()
    if pct is not None:
        return (pct / 2) - 100  # Convert to approximate dBm
    return None


# ─── Sparkline ──────────────────────────────────────────────────────────────

SPARK_CHARS = "▁▂▃▄▅▆▇█"

def sparkline(values: list, width: int = 50) -> str:
    if not values:
        return "─" * width
    arr = np.array(values[-width:])
    mn, mx = arr.min(), arr.max()
    if mx == mn:
        return SPARK_CHARS[0] * len(arr)
    norm = (arr - mn) / (mx - mn)
    return "".join(SPARK_CHARS[int(v * (len(SPARK_CHARS) - 1))] for v in norm)


def rssi_bar(rssi: float, width: int = 30) -> str:
    filled = max(0, min(width, int((rssi + 90) / 60 * width)))
    return "█" * filled + "░" * (width - filled)


# ─── Dashboard ──────────────────────────────────────────────────────────────

def make_dashboard(rssi, std_dev, threshold, window, history_rssi,
                   history_std, is_present, readings, errors, start_time):
    layout = Layout()
    layout.split_column(
        Layout(name="header", size=3),
        Layout(name="main", ratio=1),
        Layout(name="history", size=5),
        Layout(name="footer", size=3),
    )
    layout["main"].split_row(
        Layout(name="signal", ratio=3),
        Layout(name="status", ratio=2),
    )

    elapsed = int(time.time() - start_time)
    now = datetime.now().strftime("%H:%M:%S")

    # Header
    header_text = Text()
    header_text.append("  📡  WiFi Presence Detector ", style="bold white")
    header_text.append("— Windows", style="dim white")
    header_text.append(f"    {now}", style="bold cyan")
    header_text.append(f"    ⏱  {elapsed}s elapsed", style="dim")
    layout["header"].update(Panel(header_text, style="bold on #1a1a2e", box=box.HORIZONTALS))

    # Signal panel
    sig_table = Table.grid(padding=(0, 1))
    sig_table.add_column(style="dim", width=18)
    sig_table.add_column()

    rssi_str = f"{rssi:.1f} dBm" if rssi is not None else "No signal"
    rssi_color = (
        "bright_green" if rssi and rssi > -55 else
        "yellow" if rssi and rssi > -70 else "red"
    )
    bar = rssi_bar(rssi or -90)
    std_str = f"{std_dev:.3f}" if std_dev is not None else "—"
    std_color = "red" if (std_dev or 0) > threshold else "green"

    sig_table.add_row("RSSI", f"[{rssi_color}]{rssi_str}[/{rssi_color}]")
    sig_table.add_row("Signal Bar", f"[{rssi_color}]{bar}[/{rssi_color}]")
    sig_table.add_row("", "")
    sig_table.add_row("Rolling Std Dev", f"[{std_color}]{std_str}[/{std_color}]")
    sig_table.add_row("Threshold", f"[white]{threshold}[/white]")
    sig_table.add_row("Window", f"{window} samples")
    sig_table.add_row("", "")
    sig_table.add_row("Readings", f"[green]{readings}[/green]")
    sig_table.add_row("Errors", f"[red]{errors}[/red]" if errors else f"[dim]{errors}[/dim]")

    layout["signal"].update(
        Panel(sig_table, title="[bold]Signal Info", border_style="#4a90d9", box=box.ROUNDED)
    )

    # Status panel
    if is_present:
        status_text = Text("\n\n  🔴  PRESENCE\nDETECTED\n", style="bold bright_red", justify="center")
        status_style = "bright_red"
    else:
        status_text = Text("\n\n  🟢  ROOM\n  EMPTY\n", style="bold bright_green", justify="center")
        status_style = "bright_green"

    layout["status"].update(
        Panel(status_text, title="[bold]Detection Status", border_style=status_style, box=box.DOUBLE)
    )

    # History panel
    spark_rssi = sparkline(history_rssi, width=60)
    spark_std = sparkline(history_std, width=60)
    hist_table = Table.grid(padding=(0, 1))
    hist_table.add_column(style="dim", width=14)
    hist_table.add_column()
    hist_table.add_row("RSSI (60s)", f"[cyan]{spark_rssi}[/cyan]")
    hist_table.add_row("Std Dev (60s)", f"[yellow]{spark_std}[/yellow]")
    hist_table.add_row("", f"  [dim]min={'─' if not history_rssi else f'{min(history_rssi):.1f}'}  "
                           f"max={'─' if not history_rssi else f'{max(history_rssi):.1f}'} dBm[/dim]")
    layout["history"].update(
        Panel(hist_table, title="[bold]Signal History", border_style="#555", box=box.ROUNDED)
    )

    # Footer
    footer_text = Text(
        "  Press Ctrl+C to stop  •  Keep laptop still  •  Threshold from threshold.json",
        style="dim", justify="center"
    )
    layout["footer"].update(Panel(footer_text, style="on #0d0d1a", box=box.HORIZONTALS))
    return layout


# ─── Main loop ──────────────────────────────────────────────────────────────

def run_detector(threshold, window, interval):
    console = Console()
    test = get_rssi()
    if test is None:
        console.print("[red]❌ Cannot read WiFi signal. Make sure you're connected to WiFi.")
        console.print("   Test manually: [bold]netsh wlan show interfaces[/bold]")
        sys.exit(1)

    history_rssi, history_std = [], []
    buffer = collections.deque(maxlen=window)
    readings = errors = 0
    start_time = time.time()

    with Live(console=console, refresh_per_second=2, screen=True) as live:
        while True:
            rssi = get_rssi()
            if rssi is not None:
                buffer.append(rssi)
                history_rssi.append(rssi)
                history_rssi = history_rssi[-120:]
                readings += 1
            else:
                errors += 1

            std_dev = None
            is_present = False
            if len(buffer) == window:
                std_dev = float(pd.Series(list(buffer)).std())
                history_std.append(std_dev)
                history_std = history_std[-120:]
                is_present = std_dev > threshold

            live.update(make_dashboard(
                rssi=rssi, std_dev=std_dev, threshold=threshold,
                window=window, history_rssi=history_rssi, history_std=history_std,
                is_present=is_present, readings=readings, errors=errors,
                start_time=start_time,
            ))
            time.sleep(interval)


# ─── CLI ────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Live WiFi presence detector (Windows)")
    parser.add_argument("--threshold", type=float, default=None)
    parser.add_argument("--config", default="threshold.json")
    parser.add_argument("--window", type=int, default=None)
    parser.add_argument("--interval", type=float, default=1.0)
    args = parser.parse_args()

    threshold = args.threshold
    window = args.window or 10

    if threshold is None:
        config_path = Path(args.config)
        if config_path.exists():
            with open(config_path) as f:
                cfg = json.load(f)
            threshold = cfg["threshold"]
            window = args.window or cfg.get("window", 10)
            print(f"✅ Loaded threshold={threshold} window={window} from {args.config}")
        else:
            print("⚠️  threshold.json not found. Using default threshold=1.5")
            print("   Run calibrate.py first for accurate detection.")
            threshold = 1.5

    time.sleep(1)
    try:
        run_detector(threshold=threshold, window=window, interval=args.interval)
    except KeyboardInterrupt:
        print("\n\n👋 Detector stopped.")
