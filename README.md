# 📡 WiFi Presence Detector

> Detect human presence using **only your existing WiFi router and laptop** — no extra hardware, no sensors, no cost.

This project uses **WiFi signal strength (RSSI)** fluctuations to detect whether a person is present in a room. A human body absorbs and reflects WiFi signals differently than an empty room — this tool measures those changes in real time and alerts you with a live terminal dashboard.

---

## 🧠 How it works

```
[WiFi Router] ──── WiFi signals ────► [Laptop]
                                           │
                               wdutil / system_profiler
                               reads RSSI every 1 second
                                           │
                          Rolling Standard Deviation (10 samples)
                                           │
                    Std Dev > threshold → 🔴 PRESENCE DETECTED
                    Std Dev ≤ threshold → 🟢 ROOM EMPTY
```

A moving human body causes the WiFi signal to fluctuate more than an empty room. By measuring how much the signal varies over a rolling 10-second window, we can reliably detect presence.

---

## 🖥️ Requirements

| Requirement | Details |
|-------------|---------|
| **OS** | macOS (tested on macOS 12+) |
| **Hardware** | Any WiFi router + MacBook — nothing extra |
| **Python** | 3.8+ (Anaconda recommended) |
| **Packages** | `pandas`, `numpy`, `rich` |

> ⚠️ **Best results:** Place your laptop and router **in the same room**. Cross-room detection (signal through walls) is possible but less reliable with RSSI.

---

## 📁 Project Structure

```
wifi-presence/
├── rssi_logger.py      # Step 1 & 2 — collect RSSI data to CSV
├── calibrate.py        # Step 3 — compute detection threshold
├── live_detect.py      # Step 4 — live rich terminal dashboard
├── requirements.txt    # Python dependencies
├── USER_GUIDE.md       # Detailed step-by-step guide
└── data/               # Your baseline CSV files go here (git-ignored)
```

---

## ⚡ Quick Start

### 1. Clone the repo

```bash
git clone https://github.com/r-samarth/wifi-phising.git
cd wifi-phising
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

> If you get `ModuleNotFoundError`, use the full Anaconda path:
> `/opt/anaconda3/bin/python3` instead of `python3`

### 3. Collect empty room baseline (2 min)

Leave the room completely empty, then run:

```bash
python3 rssi_logger.py --output data/baseline_empty.csv --duration 120
```

### 4. Collect occupied room baseline (2 min)

Walk around actively in the room:

```bash
python3 rssi_logger.py --output data/baseline_occupied.csv --duration 120
```

### 5. Calibrate

```bash
python3 calibrate.py
```

### 6. Run live detection

```bash
python3 live_detect.py
```

---

## 📊 Live Dashboard Preview

```
╔══════════════════════════════════════════════════════════════╗
║  📡  WiFi Presence Detector — macOS           20:31:05       ║
╠══════════════════════════════════════════════════════════════╣
║  RSSI        │ -54 dBm                        ║  🔴 PRESENCE ║
║  Signal Bar  │ ████████████████░░░░░░░░░░░░░░ ║  DETECTED    ║
║  Rolling Std │ 3.21                           ║              ║
║  Threshold   │ 2.80                           ║              ║
╠══════════════════════════════════════════════════════════════╣
║  RSSI (60s)   ▁▂▃▃▄▅▅▆▅▄▃▃▂▂▃▄▅▆▇▇▆▅▄▃▂▁▂▃▃               ║
║  Std Dev(60s) ▁▁▁▂▂▃▄▅▅▄▃▃▂▁▁▁▂▃▄▅▆▇▇▆▅▄▃▂▁               ║
╚══════════════════════════════════════════════════════════════╝
```

---

## 📖 Full Guide

See **[USER_GUIDE.md](USER_GUIDE.md)** for detailed setup instructions, troubleshooting, and explanations.

---

## ⚙️ CLI Options

### `rssi_logger.py`

| Flag | Default | Description |
|------|---------|-------------|
| `--output` | `data/rssi_log.csv` | Output CSV file |
| `--duration` | `180` | Logging duration in seconds |
| `--interval` | `1.0` | Seconds between readings |

### `live_detect.py`

| Flag | Default | Description |
|------|---------|-------------|
| `--threshold` | from `threshold.json` | Manual std-dev threshold override |
| `--window` | `10` | Rolling window size in samples |
| `--interval` | `1.0` | Seconds between readings |

---

## ⚠️ Limitations

| Limitation | Workaround |
|-----------|-----------|
| RSSI is a coarse single number | Works for movement; still person detection needs larger window |
| macOS refreshes WiFi ~1/sec | Don't poll faster than 1 second |
| Laptop must stay still | Fix position before calibrating |
| Cross-room detection is harder | Place router and laptop in same room |

---

## 🔬 Want better accuracy?

Upgrade to **CSI (Channel State Information)** using two ESP32 boards (~₹500 each). CSI gives amplitude+phase data across dozens of subcarriers instead of one RSSI number — it can detect breathing, gestures, and count people.

Search: `ESP32 CSI human presence detection` for open-source toolkits.

---

## 📜 License

MIT — free to use, modify, and share.
