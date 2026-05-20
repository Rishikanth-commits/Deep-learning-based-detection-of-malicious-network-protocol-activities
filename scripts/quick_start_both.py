#!/usr/bin/env python3
"""
🚀 QUICK START: Run Both Scripts Together
This script automatically starts both live_ips_engine.py and simulate_attacks.py
to demonstrate real-time attack detection.
"""

import subprocess
import time
import sys
import os

def main():
    print("🚀 QUICK START: Live Attack Detection Demo")
    print("=" * 50)

    # Check if we're in the right directory
    if not os.path.exists('live_ips_engine.py') or not os.path.exists('simulate_attacks.py'):
        print("❌ Error: Please run this from the scripts directory!")
        print("   cd d:\\multihead_dnn\\scripts")
        print("   python quick_start_both.py")
        sys.exit(1)

    print("✅ Found both scripts in current directory")
    print()

    # Start live IPS engine in background
    print("🛡️ Starting Live IPS Engine...")
    try:
        engine_process = subprocess.Popen(
            [sys.executable, 'live_ips_engine.py'],
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            bufsize=1,
            universal_newlines=True
        )
        print("✅ Live IPS Engine started (PID: {})".format(engine_process.pid))
    except Exception as e:
        print(f"❌ Failed to start live_ips_engine.py: {e}")
        sys.exit(1)

    # Wait a bit for engine to initialize
    print("⏳ Waiting for engine to initialize...")
    time.sleep(3)

    # Check if engine is still running
    if engine_process.poll() is not None:
        print("❌ Live IPS Engine crashed during startup!")
        # Print any output
        output, _ = engine_process.communicate()
        print("Engine output:")
        print(output)
        sys.exit(1)

    print("✅ Engine appears to be running")
    print()

    # Start attack simulation
    print("🚀 Starting Attack Simulation...")
    try:
        attack_process = subprocess.Popen(
            [sys.executable, 'simulate_attacks.py'],
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            bufsize=1,
            universal_newlines=True
        )
        print("✅ Attack Simulation started (PID: {})".format(attack_process.pid))
    except Exception as e:
        print(f"❌ Failed to start simulate_attacks.py: {e}")
        engine_process.terminate()
        sys.exit(1)

    print()
    print("🎯 Both scripts are now running!")
    print("📊 Watch the live engine terminal for attack detections")
    print("🌐 Open dashboard.html to see live updates")
    print()
    print("Press Ctrl+C to stop both scripts")
    print()

    try:
        # Monitor both processes
        while True:
            # Check if attack simulation finished
            if attack_process.poll() is not None:
                print("✅ Attack simulation completed!")
                break

            # Check if engine crashed
            if engine_process.poll() is not None:
                print("❌ Live IPS Engine stopped unexpectedly!")
                break

            time.sleep(1)

    except KeyboardInterrupt:
        print("\n🛑 Stopping both scripts...")

    finally:
        # Clean up processes
        print("🔄 Terminating processes...")
        attack_process.terminate()
        engine_process.terminate()

        # Wait for clean shutdown
        try:
            attack_process.wait(timeout=5)
            engine_process.wait(timeout=5)
        except subprocess.TimeoutExpired:
            print("⚠️ Force killing processes...")
            attack_process.kill()
            engine_process.kill()

        print("✅ Both scripts stopped")
        print()
        print("🎉 Demo complete! Check dashboard.html for results")

if __name__ == "__main__":
    main()
```
[123] Flow → 127.0.0.1:xxxxx → 127.0.0.1:8888 | Pkts: 80 | Dur: 2.0s | Service: FuzzAgent-1234
   ⚠️ ATTACK at 14:30:15 | Type: Fuzzers | Conf: 0.95
   From: 127.0.0.1:xxxxx → To: 127.0.0.1:8888 (FuzzAgent-1234)
   → Alert pushed to Firebase

[124] Flow → 127.0.0.1:xxxxx → 127.0.0.1:8888 | Pkts: 160 | Dur: 2.4s | Service: ExploitKit/2.0
   ⚠️ ATTACK at 14:30:20 | Type: Exploits | Conf: 0.92
   From: 127.0.0.1:xxxxx → To: 127.0.0.1:8888 (ExploitKit/2.0)
   → Alert pushed to Firebase
```

### **Step 4: Check Dashboard**
Open `dashboard.html` in browser - you should see:
- ✅ Attack count increasing
- ✅ Live detections table updating
- ✅ Different attack types (Fuzzers, Exploits, Reconnaissance, DoS)

---

## 🔧 Troubleshooting

### **Problem: "No attacks detected"**

**Check 1: Network Interface**
```bash
# In live_ips_engine.py, line ~147, check:
PREFERRED_INTERFACE = r"\Device\NPF_{13799CDE-1F7A-46C4-914C-F8BFFC2F5EDB}"
# This must match your actual network interface!
```

**Find your correct interface:**
```bash
# Run this command to see available interfaces:
python -c "from nfstream import NFStreamer; print([dev for dev in NFStreamer.get_interfaces()])"
```

**Check 2: Both scripts targeting same interface**
- `simulate_attacks.py` sends to `127.0.0.1:8888`
- `live_ips_engine.py` captures from your network interface
- Both must be on the same machine/network

**Check 3: Firewall blocking**
```bash
# Temporarily disable Windows Firewall for testing:
# Windows Security → Firewall & network protection → Private network → Off
```

### **Problem: "Streamer failed" error**

**Solution: Update network interface**
```python
# In live_ips_engine.py, change this line:
PREFERRED_INTERFACE = r"\Device\NPF_{YOUR_INTERFACE_ID}"

# Find your interface ID by running:
python -c "import scapy.all as scapy; print(scapy.get_if_list())"
```

### **Problem: "Connection refused" in simulation**

**This is NORMAL!** The attacks will still be detected because:
- Packets are sent even if connection fails
- NFStreamer captures the packet attempts
- Detection works on packet patterns, not successful connections

---

## 🧪 Test Your Setup

### **Run Automated Test**
```bash
cd d:\multihead_dnn\scripts
python test_live_detection.py
```

This will:
- ✅ Start live engine automatically
- ✅ Run attack simulation
- ✅ Check if attacks were detected
- ✅ Report success/failure

### **Manual Test**
```bash
# Terminal 1: Start live engine
python live_ips_engine.py

# Terminal 2: Run quick test
python -c "
import socket
for i in range(50):
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(1)
        s.connect(('127.0.0.1', 8888))
        s.send(b'GET / HTTP/1.1\r\nUser-Agent: FuzzAgent-Test\r\n\r\n')
        s.close()
    except: pass
print('Test packets sent - check live engine for detection')
"
```

---

## 📊 Expected Detection Results

### **Attack Simulation Output:**
```
CYCLE #0 - FUZZERS Attack Simulation
[Fuzzers] Starting simulation → 127.0.0.1:8888
   Will send 40 packets with 0.05s delay between each
[Fuzzers] Completed - 40 requests sent

CYCLE #0 - EXPLOITS Attack Simulation
[Exploits] Starting simulation → 127.0.0.1:8888
   Will send 80 packets with 0.03s delay between each
[Exploits] Completed - 80 requests sent
```

### **Live Engine Detection Output:**
```
[45] Flow → 127.0.0.1:54321 → 127.0.0.1:8888 | Pkts: 80 | Dur: 2.0s | Service: FuzzAgent-1234
   ⚠️ ATTACK at 14:30:15 | Type: Fuzzers | Conf: 0.95

[46] Flow → 127.0.0.1:54322 → 127.0.0.1:8888 | Pkts: 160 | Dur: 2.4s | Service: ExploitKit/2.0
   ⚠️ ATTACK at 14:30:20 | Type: Exploits | Conf: 0.92
```

### **Dashboard Results:**
- **Total Flows**: Increasing
- **Attacks Detected**: 4+ (one for each attack type)
- **Live Detections Table**: Shows all attack types with timestamps

---

## ⚙️ Configuration Options

### **Change Attack Intensity**
```python
# In simulate_attacks.py, modify these functions:
def sig_fuzzer():
    run_aggressive_attack("Fuzzers", 100, 0.02)  # More packets, faster

def sig_dos():
    run_aggressive_attack("DoS", 1000, 0.001)    # Very aggressive
```

### **Change Target Port**
```python
# In simulate_attacks.py:
run_aggressive_attack("DoS", 350, 0.005, target_ip='127.0.0.1', port=9999)
```

### **Add More Attack Types**
```python
def sig_custom():
    run_aggressive_attack("CustomAttack", 200, 0.02)

# Add to attack_functions list
attack_functions.append(("Custom", sig_custom))
```

---

## 🎯 Success Checklist

- [ ] `python live_ips_engine.py` starts without errors
- [ ] Shows "SUCCESS! Hooked into Wi-Fi!"
- [ ] `python simulate_attacks.py` starts and shows attack cycles
- [ ] Live engine shows "ATTACK detected" messages
- [ ] Dashboard shows increasing attack counts
- [ ] Live detections table populates with attacks
- [ ] Different attack types appear (Fuzzers, Exploits, Recon, DoS)

---

## 🚨 Common Issues & Fixes

| Problem | Symptom | Solution |
|---------|---------|----------|
| **No detection** | Attacks run but no "ATTACK" messages | Check network interface ID in live_ips_engine.py |
| **Streamer failed** | Engine crashes on startup | Update PREFERRED_INTERFACE to your actual interface |
| **Connection refused** | Simulation shows errors | Normal - packets still sent, detection still works |
| **Firewall blocking** | No traffic captured | Temporarily disable Windows Firewall |
| **Wrong interface** | External traffic not captured | Use `NFStreamer.get_interfaces()` to find correct ID |

---

## 📞 Quick Commands

```bash
# Test if both scripts work
python test_live_detection.py

# Start live monitoring
python live_ips_engine.py

# Start attack simulation
python simulate_attacks.py

# Check network interfaces
python -c "from nfstream import NFStreamer; print(NFStreamer.get_interfaces())"
```

---

**🎉 Now both scripts work together! Run them and watch real-time attack detection!**</content>
<parameter name="filePath">d:\multihead_dnn\LIVE_ATTACK_DETECTION_GUIDE.md