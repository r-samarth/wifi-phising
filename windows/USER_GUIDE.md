# 🪟 USER GUIDE — Windows

> **macOS users:** see [macos/USER_GUIDE.md](../macos/USER_GUIDE.md)

A complete step-by-step guide to setting up and running the WiFi Presence Detector on **Windows 10 / Windows 11**.

---

## Table of Contents

1. [What You Need](#1-what-you-need)
2. [How It Works](#2-how-it-works)
3. [Installation](#3-installation)
4. [Room Setup Tips](#4-room-setup-tips)
5. [Step 1 — Collect Empty Room Data](#5-step-1--collect-empty-room-data)
6. [Step 2 — Collect Occupied Room Data](#6-step-2--collect-occupied-room-data)
7. [Step 3 — Calibrate](#7-step-3--calibrate)
8. [Step 4 — Live Detection Dashboard](#8-step-4--live-detection-dashboard)
9. [Understanding the Dashboard](#9-understanding-the-dashboard)
10. [Troubleshooting](#10-troubleshooting)
11. [Tips for Better Accuracy](#11-tips-for-better-accuracy)
12. [FAQ](#12-faq)

---

## 1. What You Need

| Item | Notes |
|------|-------|
| **Windows PC / Laptop** | Windows 10 or 11, with WiFi |
| **WiFi Router** | Your existing home router — no modifications needed |
| **Python 3.8+** | Download from [python.org](https://www.python.org/downloads/) |
| **Command Prompt or PowerShell** | Built into Windows |

No extra hardware, no sensors, no router firmware changes.

---

## 2. How It Works

Your WiFi router constantly sends signals to your laptop. A **human body absorbs and reflects** WiFi signals differently than an empty room, causing the signal strength to fluctuate.

```
Empty room:    signal: 85% 85% 85% 84% 85%   → steady → low variance
Person enters: signal: 85% 79% 91% 77% 88%   → wobbly → high variance
```

This tool samples WiFi signal strength every second using the built-in Windows `netsh` command. When the signal wobbles more than a calibrated threshold, it detects a person is present.

---

## 3. Installation

### Step A — Install Python

1. Go to [python.org/downloads](https://www.python.org/downloads/)
2. Download the latest Python 3.x installer
3. Run the installer — **tick "Add Python to PATH"** before clicking Install

Verify Python is installed:
```cmd
python --version
```
Should show: `Python 3.x.x`

---

### Step B — Clone or Download the project

**Option 1 — Git (recommended):**
```cmd
git clone https://github.com/r-samarth/wifi-phising.git
cd wifi-phising
```

Your Windows scripts are inside the `windows\` folder. Run all commands from the **project root** (`wifi-phising\`).

**Option 2 — Download ZIP:**
1. Go to [github.com/r-samarth/wifi-phising](https://github.com/r-samarth/wifi-phising)
2. Click **Code → Download ZIP**
3. Extract and open the folder

---

### Step C — Install Python packages

Open **Command Prompt** in the project folder and run:
```cmd
pip install -r requirements.txt
```

---

### Step D — Create the data folder

```cmd
mkdir data
```

---

### Step E — Test WiFi reading

Run this in Command Prompt to confirm your WiFi signal is readable:
```cmd
netsh wlan show interfaces
```

Look for a line like:
```
Signal                 : 85%
```

If you see this, you're ready. If not, make sure your laptop is connected to WiFi.

---

## 4. Room Setup Tips

> ✅ **Most important: Place your laptop and router in the SAME room.**

| Setup | Result |
|-------|--------|
| Laptop + router in same room | ✅ Best accuracy |
| Laptop and router in different rooms | ⚠️ Harder — signal travels through wall |

**Other tips:**
- Place the laptop on a **desk or table** — not on your lap
- Keep it **completely still** during all steps
- Remove fans, pets, or other moving things during calibration
- Stay at least 1 metre from the router

---

## 5. Step 1 — Collect Empty Room Data

Open **Command Prompt** in the project folder, then:

```cmd
python windows\rssi_logger.py --output data\baseline_empty.csv --duration 120
```

> ✅ Run this from the **project root folder** (`wifi-phising\`), not from inside `windows\`

**What to do:**
1. Start the command
2. Walk **out of the room**
3. Stay out for the full 2 minutes
4. Come back after "✅ Done" appears

You'll see:
```
[  1s] 20:32:01  RSSI: -57.5 dBm  [█████████████░░░░░░░░░░░░░░░░░]
[  2s] 20:32:02  RSSI: -57.5 dBm  [█████████████░░░░░░░░░░░░░░░░░]
```

---

## 6. Step 2 — Collect Occupied Room Data

```cmd
python windows\rssi_logger.py --output data\baseline_occupied.csv --duration 120
```

> ✅ Run from the **project root folder**

**What to do:**
1. Stay in the room
2. **Walk back and forth actively**
3. Wave your arms, change positions
4. Don't just stand still — movement creates the signal changes

---

## 7. Step 3 — Calibrate

`calibrate.py` is in the **root folder** and works on both Windows and macOS:

```cmd
python calibrate.py
```

> ✅ Run from the **project root folder** (`wifi-phising\`)

**Good output:**
```
📊 EMPTY ROOM     → Rolling std mean: 0.45
📊 OCCUPIED ROOM  → Rolling std mean: 2.80
🎯 THRESHOLD: 1.62
✅ Good separation! Gap: 2.35
```

**Bad output (gap too small):**
```
⚠️  WARNING: Gap is small (0.2) — try recollecting baselines
```

If the gap is small, delete and redo:
```cmd
del data\baseline_empty.csv data\baseline_occupied.csv threshold.json
```
Then repeat Steps 5 and 6.

---

## 8. Step 4 — Live Detection Dashboard

```cmd
python windows\live_detect.py
```

> ✅ Run from the **project root folder**

The dashboard takes over your terminal. Walk in and out of the room — the status flips within ~10 seconds.

Press `Ctrl+C` to stop.

**Manual threshold override (if too many false positives):**
```cmd
python windows\live_detect.py --threshold 2.5
```

---

## 9. Understanding the Dashboard

```
╔══════════════════════════════════════════════════════════════╗
║  📡  WiFi Presence Detector — Windows        20:31:05        ║
╠══════════════════════════════════════════════════════════════╣
║  RSSI          -57.5 dBm               ║  🔴 PRESENCE        ║
║  Signal Bar    ██████████░░░░░░░░░░░░  ║  DETECTED           ║
║  Rolling Std   3.21                    ║                     ║
║  Threshold     2.80                    ║                     ║
╠══════════════════════════════════════════════════════════════╣
║  RSSI history:  ▁▂▃▃▄▅▅▆▅▄▃▃▂▂▃▄▅▆▇▇▆▅▄▃                   ║
╚══════════════════════════════════════════════════════════════╝
```

| Element | Meaning |
|---------|---------|
| **RSSI** | Signal strength converted from Windows % to dBm. Closer to 0 = stronger |
| **Rolling Std** | How much the signal varied in the last 10 seconds |
| **Threshold** | Set by calibration — the boundary between empty and occupied |
| **🔴 PRESENCE DETECTED** | Rolling Std > Threshold |
| **🟢 ROOM EMPTY** | Rolling Std ≤ Threshold |

---

## 10. Troubleshooting

### ❌ `python` not recognized

Python is not in your PATH. Re-install Python and tick **"Add Python to PATH"**.

Or use the full path: `C:\Users\YourName\AppData\Local\Programs\Python\Python3x\python.exe`

---

### ❌ `pip` not recognized

```cmd
python -m pip install -r requirements.txt
```

---

### ❌ `ModuleNotFoundError: No module named 'pandas'`

```cmd
pip install pandas numpy rich
```

---

### ❌ `netsh wlan show interfaces` shows nothing / no Signal line

- Make sure your laptop is **connected to WiFi** (not Ethernet only)
- Check WiFi icon in the taskbar — it should show connected

---

### ❌ Signal not changing / detection not working

- Make sure laptop and router are in the **same room**
- Move around more actively during the occupied baseline
- Try lowering threshold: `python windows\live_detect.py --threshold 0.8`

---

### ❌ Too many false positives

```cmd
python windows\live_detect.py --threshold 2.5
```

Or re-calibrate with a longer duration:
```cmd
python windows\rssi_logger.py --output data\baseline_empty.csv --duration 180
python windows\rssi_logger.py --output data\baseline_occupied.csv --duration 180
python calibrate.py
```

---

## 11. Tips for Better Accuracy

| Tip | Why |
|----|-----|
| Same room for router + laptop | Strongest signal change per person |
| Laptop completely still | Moving it = false positive |
| Calibrate in the same spot you'll detect | Same furniture, same positions |
| Use `--window 20` | More stable readings (but 20s to respond) |
| Use `--window 5` | Faster response, but jittery |

---

## 12. FAQ

**Q: Do I need internet? Just WiFi?**
A: Just WiFi. Your laptop only needs to be connected to the router — no internet required.

**Q: Does it work when I sit perfectly still?**
A: RSSI works best for movement detection. A completely still person is harder to detect. Breathing may cause subtle changes but isn't reliable.

**Q: Can it detect people in another room?**
A: Unlikely with RSSI alone. For multi-room detection, look into ESP32 CSI-based setups.

**Q: Will it drain my battery?**
A: No — `netsh` is a lightweight command. Running this 24/7 has minimal impact.

**Q: The signal percentage stays at the same number — is that normal?**
A: Windows updates `netsh` every ~1 second. Some drivers round the percentage. If it's always the same, try standing close to the router and waving your arm — you should see it change by at least 1–2%.

---

*For macOS instructions → [macos/USER_GUIDE.md](../macos/USER_GUIDE.md)*
