# 📡 WiFi Presence Detector

> Detect human presence using **only your existing WiFi router and laptop** — no extra hardware, no sensors, no cost.

---

## 👇 Choose Your Platform

<table>
<tr>
<td width="50%" align="center">

### 🍎 macOS

**Scripts folder:** `macos/`

**Full guide:** [macos/USER_GUIDE.md](macos/USER_GUIDE.md)

```bash
# Run from the project root
python3 macos/rssi_logger.py ...
python3 calibrate.py
python3 macos/live_detect.py
```

</td>
<td width="50%" align="center">

### 🪟 Windows

**Scripts folder:** `windows\`

**Full guide:** [windows/USER_GUIDE.md](windows/USER_GUIDE.md)

```cmd
:: Run from the project root
python windows\rssi_logger.py ...
python calibrate.py
python windows\live_detect.py
```

</td>
</tr>
</table>

---

## 📁 Project Structure

```
wifi-phising/
│
├── 🍎 macos/
│   ├── rssi_logger.py       ← macOS RSSI logger (uses system_profiler)
│   ├── live_detect.py       ← macOS live dashboard
│   └── USER_GUIDE.md        ← Full macOS setup guide
│
├── 🪟 windows/
│   ├── rssi_logger.py       ← Windows RSSI logger (uses netsh)
│   ├── live_detect.py       ← Windows live dashboard
│   └── USER_GUIDE.md        ← Full Windows setup guide
│
├── calibrate.py             ← ✅ Shared — works on BOTH platforms
├── requirements.txt         ← pandas, numpy, rich
├── README.md
└── data/                    ← Your CSV baselines go here (git-ignored)
```

> **`calibrate.py` is shared** — you always run it from the root folder, regardless of your OS.

---

## 🧠 How it works

```
[WiFi Router] ──── WiFi signals ────► [Laptop]
                                           │
                          Reads signal strength (RSSI) every 1s
                          macOS: system_profiler | Windows: netsh
                                           │
                     Rolling Standard Deviation (10-sample window)
                                           │
              Std Dev > threshold → 🔴 PRESENCE DETECTED
              Std Dev ≤ threshold → 🟢 ROOM EMPTY
```

A human body absorbs and reflects WiFi signals. This causes the signal to **wobble** when someone is present. The tool measures that wobble.

---

## ⚡ Quick Start — macOS

> 📖 For full details → **[macos/USER_GUIDE.md](macos/USER_GUIDE.md)**

```bash
# 1. Clone
git clone https://github.com/r-samarth/wifi-phising.git
cd wifi-phising

# 2. Install packages
pip install -r requirements.txt

# 3. Empty room baseline — leave the room while this runs (2 min)
python3 macos/rssi_logger.py --output data/baseline_empty.csv --duration 120

# 4. Occupied room baseline — walk around actively (2 min)
python3 macos/rssi_logger.py --output data/baseline_occupied.csv --duration 120

# 5. Calibrate — auto-computes threshold
python3 calibrate.py

# 6. Live detection dashboard
python3 macos/live_detect.py
```

---

## ⚡ Quick Start — Windows

> 📖 For full details → **[windows/USER_GUIDE.md](windows/USER_GUIDE.md)**

Open **Command Prompt** or **PowerShell**:

```cmd
:: 1. Clone
git clone https://github.com/r-samarth/wifi-phising.git
cd wifi-phising

:: 2. Install packages
pip install -r requirements.txt

:: 3. Empty room baseline — leave the room while this runs (2 min)
python windows\rssi_logger.py --output data\baseline_empty.csv --duration 120

:: 4. Occupied room baseline — walk around actively (2 min)
python windows\rssi_logger.py --output data\baseline_occupied.csv --duration 120

:: 5. Calibrate — auto-computes threshold
python calibrate.py

:: 6. Live detection dashboard
python windows\live_detect.py
```

---

## 📊 Live Dashboard Preview

```
╔══════════════════════════════════════════════════════════════╗
║  📡  WiFi Presence Detector              20:31:05   ⏱ 42s   ║
╠══════════════════════════════════════════════════════════════╣
║  RSSI          -54 dBm                  ║  🔴 PRESENCE       ║
║  Signal Bar    ████████████░░░░░░░░░░░  ║  DETECTED          ║
║  Rolling Std   3.21                     ║                    ║
║  Threshold     2.80                     ║                    ║
╠══════════════════════════════════════════════════════════════╣
║  RSSI (60s)   ▁▂▃▃▄▅▅▆▅▄▃▃▂▂▃▄▅▆▇▇▆▅▄▃▂▁▂▃▃                ║
╚══════════════════════════════════════════════════════════════╝
```

---

## ⚙️ CLI Options (both platforms)

### `rssi_logger.py`
| Flag | Default | Description |
|------|---------|-------------|
| `--output` | `data/rssi_log.csv` | Output CSV file |
| `--duration` | `180` | Duration in seconds |
| `--interval` | `1.0` | Seconds between readings |

### `live_detect.py`
| Flag | Default | Description |
|------|---------|-------------|
| `--threshold` | from `threshold.json` | Manual override |
| `--window` | `10` | Rolling window size |
| `--interval` | `1.0` | Seconds between readings |

---

## ⚠️ Key Tips

| Tip | Why |
|-----|-----|
| **Router + laptop in the same room** | Cross-room detection is unreliable with RSSI |
| **Keep laptop completely still** | Moving it triggers false positives |
| **Walk around actively** for occupied baseline | Standing still won't create enough signal change |
| **Re-calibrate** if detection seems off | Environment changes (furniture, time of day) affect it |

---

## 🔬 Want better accuracy?

Upgrade to **CSI (Channel State Information)** using two ESP32 boards (~₹500 / ~$6 each):
- Detects breathing and fine gestures
- Works across rooms
- See: `ESP32 CSI human presence detection` on GitHub

---

## 📜 License

MIT — free to use, modify, and share.
