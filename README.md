# 📡 WiFi Presence Detector

> Detect human presence using **only your existing WiFi router and laptop** — no extra hardware, no sensors, no cost.
>
> Works on **macOS** and **Windows**.

This project uses **WiFi signal strength (RSSI)** fluctuations to detect whether a person is present in a room. A human body absorbs and reflects WiFi signals differently than an empty room — this tool measures those changes in real time with a live terminal dashboard.

---

## 🧠 How it works

```
[WiFi Router] ──── WiFi signals ────► [Laptop]
                                           │
                             Reads RSSI every 1 second
                             (system_profiler on Mac / netsh on Windows)
                                           │
                          Rolling Standard Deviation (10 samples)
                                           │
                    Std Dev > threshold → 🔴 PRESENCE DETECTED
                    Std Dev ≤ threshold → 🟢 ROOM EMPTY
```

A moving human body causes the WiFi signal to fluctuate more than an empty room. The tool measures this fluctuation with a rolling 10-second window and compares it to a calibrated threshold.

---

## 📁 Project Structure

```
wifi-phising/
├── 📂 mac/                     ← macOS scripts
│   (rssi_logger, live_detect, calibrate are in root)
│
├── 📂 windows/                 ← Windows scripts
│   ├── rssi_logger.py          # Windows RSSI logger (uses netsh)
│   ├── live_detect.py          # Windows live dashboard
│   └── USER_GUIDE_WINDOWS.md  # Full Windows guide
│
├── rssi_logger.py              # macOS RSSI logger (uses system_profiler)
├── calibrate.py                # Works on BOTH macOS and Windows
├── live_detect.py              # macOS live dashboard
├── USER_GUIDE.md               # Full macOS guide
├── requirements.txt
└── data/                       # Your CSV baselines go here (git-ignored)
```

---

## 🖥️ Choose Your Platform

| | macOS | Windows |
|---|---|---|
| **RSSI method** | `system_profiler` / `wdutil` | `netsh wlan show interfaces` |
| **Scripts folder** | Root (`/`) | `windows/` |
| **Full guide** | [USER_GUIDE.md](USER_GUIDE.md) | [USER_GUIDE_WINDOWS.md](windows/USER_GUIDE_WINDOWS.md) |
| **Requires sudo?** | No | No |
| **Python needed** | Yes | Yes |

---

## ⚡ Quick Start — macOS

```bash
# 1. Clone
git clone https://github.com/r-samarth/wifi-phising.git
cd wifi-phising

# 2. Install dependencies
pip install -r requirements.txt

# 3. Empty room baseline (2 min) — leave the room while this runs
python3 rssi_logger.py --output data/baseline_empty.csv --duration 120

# 4. Occupied room baseline (2 min) — walk around actively
python3 rssi_logger.py --output data/baseline_occupied.csv --duration 120

# 5. Calibrate
python3 calibrate.py

# 6. Live detection dashboard
python3 live_detect.py
```

📖 Full macOS guide → **[USER_GUIDE.md](USER_GUIDE.md)**

---

## ⚡ Quick Start — Windows

Open **Command Prompt** or **PowerShell**:

```cmd
:: 1. Clone
git clone https://github.com/r-samarth/wifi-phising.git
cd wifi-phising

:: 2. Install dependencies
pip install -r requirements.txt

:: 3. Empty room baseline (2 min) — leave the room while this runs
python windows\rssi_logger.py --output data\baseline_empty.csv --duration 120

:: 4. Occupied room baseline (2 min) — walk around actively
python windows\rssi_logger.py --output data\baseline_occupied.csv --duration 120

:: 5. Calibrate (works on both platforms)
python calibrate.py

:: 6. Live detection dashboard
python windows\live_detect.py
```

📖 Full Windows guide → **[USER_GUIDE_WINDOWS.md](windows/USER_GUIDE_WINDOWS.md)**

---

## 📊 Live Dashboard Preview

```
╔══════════════════════════════════════════════════════════════╗
║  📡  WiFi Presence Detector              20:31:05   ⏱ 42s   ║
╠══════════════════════════════════════════════════════════════╣
║  RSSI          -54 dBm                  ║  🔴 PRESENCE       ║
║  Signal Bar    ████████████░░░░░░░░░░░  ║  DETECTED          ║
║  Rolling Std   3.21   ◄ above threshold ║                    ║
║  Threshold     2.80                     ║                    ║
║  Window        10 samples               ║                    ║
╠══════════════════════════════════════════════════════════════╣
║  RSSI (60s)   ▁▂▃▃▄▅▅▆▅▄▃▃▂▂▃▄▅▆▇▇▆▅▄▃▂▁▂▃▃                ║
║  Std Dev(60s) ▁▁▁▂▂▃▄▅▅▄▃▃▂▁▁▁▂▃▄▅▆▇▇▆▅▄▃▂▁                ║
╚══════════════════════════════════════════════════════════════╝
```

---

## ⚙️ CLI Options

### `rssi_logger.py` (both platforms)

| Flag | Default | Description |
|------|---------|-------------|
| `--output` | `data/rssi_log.csv` | Output CSV file path |
| `--duration` | `180` | Logging duration in seconds |
| `--interval` | `1.0` | Seconds between readings |

### `live_detect.py` (both platforms)

| Flag | Default | Description |
|------|---------|-------------|
| `--threshold` | from `threshold.json` | Manual std-dev threshold override |
| `--window` | `10` | Rolling window size in samples |
| `--interval` | `1.0` | Seconds between readings |

---

## ⚠️ Key Tips (Both Platforms)

| Tip | Why it matters |
|-----|---------------|
| **Router and laptop in the same room** | Cross-room detection is unreliable with RSSI |
| **Keep laptop completely still** | Moving it changes RSSI the same as a person |
| **Actively walk around** during occupied baseline | Standing still = low variance = bad baseline |
| **Recalibrate** if detection is poor | Different times of day, furniture changes affect it |

---

## 🔬 Want better accuracy?

Upgrade to **CSI (Channel State Information)** using two ESP32 boards (~₹500 / ~$6 each):
- Can detect breathing, fine gestures
- Works across rooms
- Search: `ESP32 CSI human presence detection` for open-source toolkits

---

## 📜 License

MIT — free to use, modify, and share.
