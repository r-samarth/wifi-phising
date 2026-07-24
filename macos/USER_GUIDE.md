# 🍎 USER GUIDE — macOS

> **Windows users:** see [windows/USER_GUIDE.md](../windows/USER_GUIDE.md)

A complete, step-by-step guide to setting up and running the WiFi Presence Detector on **macOS 12 Monterey and later**.

---

## Table of Contents

1. [What You Need](#1-what-you-need)
2. [How It Works (Simple Explanation)](#2-how-it-works-simple-explanation)
3. [Installation](#3-installation)
4. [Room Setup Tips](#4-room-setup-tips)
5. [Step 1 — Collect Empty Room Data](#5-step-1--collect-empty-room-data)
6. [Step 2 — Collect Occupied Room Data](#6-step-2--collect-occupied-room-data)
7. [Step 3 — Calibrate (Compute Threshold)](#7-step-3--calibrate-compute-threshold)
8. [Step 4 — Run Live Detection Dashboard](#8-step-4--run-live-detection-dashboard)
9. [Understanding the Dashboard](#9-understanding-the-dashboard)
10. [Troubleshooting](#10-troubleshooting)
11. [Tips for Better Accuracy](#11-tips-for-better-accuracy)
12. [FAQ](#12-faq)

---

## 1. What You Need

| Item | Notes |
|------|-------|
| **MacBook** (any model) | Must have WiFi |
| **WiFi Router** | Your existing home router — no special firmware needed |
| **Python 3.8+** | Anaconda recommended |
| **Terminal** | Built into macOS (search "Terminal" in Spotlight) |

That's it. No extra sensors, no hardware purchases, no router modifications.

---

## 2. How It Works (Simple Explanation)

Imagine your WiFi router is constantly shouting across the room to your laptop. In an **empty room**, those "shouts" arrive at a steady, consistent volume. But when **a person walks in**, their body blocks and bounces the signal — like putting your hand near a speaker. The volume wobbles.

This tool measures how much the signal wobbles every second. If it wobbles more than a set threshold → someone is there.

```
Empty room:    signal: -54 -54 -55 -54 -54   (steady → low variance)
Person enters: signal: -54 -58 -51 -60 -53   (wobbly → high variance)
```

---

## 3. Installation

### Step A — Clone the project

```bash
git clone https://github.com/r-samarth/wifi-phising.git
cd wifi-phising
```

Your macOS scripts are inside the `macos/` folder. Run all commands from the **project root** (`wifi-phising/`).

### Step B — Install Python packages

```bash
pip install -r requirements.txt
```

If you see `ModuleNotFoundError` when running scripts later, use the full Anaconda Python path instead of `python3`:

```bash
/opt/anaconda3/bin/python3 your_script.py
```

### Step C — Create the data folder

```bash
mkdir -p data
```

---

## 4. Room Setup Tips

> ✅ **Most important rule: Place your laptop and router in the SAME room.**

| Setup | Result |
|-------|--------|
| Laptop + router in same room | ✅ Best — signal changes are large and clear |
| Laptop in one room, router in another | ⚠️ Harder — signal travels through wall, changes are subtle |

**Other tips:**
- Put the laptop on a table, **not on your lap** — it must stay perfectly still
- Keep the laptop at least 1 metre away from the router
- Remove other moving things from the room during calibration (fans, pets)

---

## 5. Step 1 — Collect Empty Room Data

This records what the WiFi signal looks like when **nobody is in the room**.

```bash
python3 macos/rssi_logger.py --output data/baseline_empty.csv --duration 120
```

**What to do:**
1. Start the command
2. Walk OUT of the room
3. Stay out for the full 2 minutes
4. Come back only after "✅ Done" appears

You'll see readings like:
```
[  1s] 20:32:01  RSSI:  -54 dBm  [████████████░░░░░░░░░░░░░░░░░░]
[  2s] 20:32:02  RSSI:  -54 dBm  [████████████░░░░░░░░░░░░░░░░░░]
```

---

## 6. Step 2 — Collect Occupied Room Data

This records what the WiFi signal looks like when **a person is actively moving in the room**.

```bash
python3 macos/rssi_logger.py --output data/baseline_occupied.csv --duration 120
```

**What to do:**
1. Start the command
2. Stay in the room and **actively move around**:
   - Walk back and forth
   - Wave your arms
   - Change positions frequently
3. Don't just stand still — movement is what creates the signal changes

---

## 7. Step 3 — Calibrate (Compute Threshold)

This analyses both files and automatically sets the detection threshold.

```bash
python3 calibrate.py
```

> `calibrate.py` is in the **root folder** — it works for both macOS and Windows.

**Good output looks like:**
```
📊 EMPTY ROOM     → Rolling std mean: 0.45
📊 OCCUPIED ROOM  → Rolling std mean: 2.80
🎯 THRESHOLD: 1.62
✅ Good separation! Gap: 2.35
```

**Bad output (re-collect baselines if you see this):**
```
⚠️  WARNING: The gap between empty and occupied is small (0.2)
```

If the gap is small, it means the two conditions look too similar. Causes:
- You were still in the room during the "empty" baseline
- You didn't move enough during the "occupied" baseline
- Laptop and router are in different rooms (try moving them together)

**To start over:**
```bash
rm -f data/baseline_empty.csv data/baseline_occupied.csv threshold.json
# Then repeat Steps 5 and 6
```

---

## 8. Step 4 — Run Live Detection Dashboard

```bash
python3 macos/live_detect.py
```

The dashboard takes over your terminal. Walk in and out of the room — the status should flip within ~10 seconds.

Press `Ctrl+C` to stop.

**Manual threshold override** (if you get too many false positives):
```bash
python3 live_detect.py --threshold 2.5
```

---

## 9. Understanding the Dashboard

```
╔══════════════════════════════════════════════════════════╗
║  📡  WiFi Presence Detector — macOS      20:31:05        ║
╠══════════════════════════════════════════════════════════╣
║  RSSI          -54 dBm                  ║  🔴 PRESENCE   ║
║  Signal Bar    ████████████░░░░░░░░░░░  ║  DETECTED      ║
║  Rolling Std   3.21   ← current         ║                ║
║  Threshold     2.80   ← your baseline   ║                ║
║  Window        10 samples               ║                ║
╠══════════════════════════════════════════════════════════╣
║  RSSI history (last 60s):                                ║
║  ▁▂▃▃▄▅▅▆▅▄▃▃▂▂▃▄▅▆▇▇▆▅▄▃                               ║
╚══════════════════════════════════════════════════════════╝
```

| Element | Meaning |
|---------|---------|
| **RSSI** | Current signal strength in dBm. Closer to 0 = stronger. Typical range: -40 (strong) to -80 (weak) |
| **Rolling Std** | How much the signal has varied in the last 10 seconds |
| **Threshold** | The boundary set by calibration |
| **🔴 PRESENCE DETECTED** | Rolling Std > Threshold |
| **🟢 ROOM EMPTY** | Rolling Std ≤ Threshold |
| **Sparkline** | Visual history of signal variation over the last 60 seconds |

---

## 10. Troubleshooting

### ❌ `ModuleNotFoundError: No module named 'pandas'`

Your terminal is using the wrong Python (system Python instead of Anaconda).

**Fix:** Use the full path:
```bash
/opt/anaconda3/bin/python3 calibrate.py
/opt/anaconda3/bin/python3 live_detect.py
```

Or activate conda:
```bash
conda activate base
```

---

### ❌ `No reading / RSSI is None`

**Test manually:**
```bash
system_profiler SPAirPortDataType | grep Signal
```

Should show: `Signal / Noise: -54 dBm / -93 dBm`

If nothing shows, your Mac is not connected to WiFi. Connect and try again.

---

### ❌ `File not found: data/baseline_empty.csv`

You haven't collected the baseline data yet. Run Steps 5 and 6 first.

---

### ❌ Detection not working / too many false positives

- Raise the threshold: `python3 live_detect.py --threshold 2.5`
- Re-calibrate with more active movement in the occupied baseline
- Move laptop and router to the same room

---

### ❌ Status never changes to PRESENCE DETECTED

- Make sure you're moving actively (don't just stand still)
- Check if the calibration gap was large enough
- Try lowering the threshold: `python3 live_detect.py --threshold 0.8`

---

## 11. Tips for Better Accuracy

| Tip | Why |
|----|-----|
| Same room for router + laptop | Strongest signal change per person |
| Laptop completely still | Any laptop movement = false positive |
| Calibrate in the same conditions you'll detect in | Same time of day, same furniture layout |
| Larger window (`--window 20`) | More stable, but slower to respond |
| Smaller window (`--window 5`) | Faster, but more jittery |

---

## 12. FAQ

**Q: Does the laptop need internet access?**
A: No. It just needs to be connected to your WiFi router (even with no internet).

**Q: Does it work when I'm perfectly still (not moving)?**
A: RSSI detection works best for movement. A completely still person is much harder to detect. Breathing can sometimes cause subtle changes but it's not reliable with RSSI alone.

**Q: Can I detect people in a different room?**
A: Possible but unreliable with RSSI. For cross-room detection, upgrade to CSI (see README).

**Q: Can I monitor multiple rooms?**
A: Not with this RSSI setup — you'd need one laptop per room. With CSI and multiple ESP32 nodes, multi-room detection is possible.

**Q: Will this drain my battery?**
A: Minimal. The script polls WiFi once per second using `system_profiler` which is a lightweight command.

**Q: Can I run this 24/7?**
A: Yes. Just keep the script running in a Terminal window. It uses very little CPU.

---

*Built with Python · Uses only macOS built-in tools · No special hardware required*

---

*For Windows instructions → [windows/USER_GUIDE.md](../windows/USER_GUIDE.md)*
