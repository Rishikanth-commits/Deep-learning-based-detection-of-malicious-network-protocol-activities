#!/usr/bin/env python3
"""
🎯 START DASHBOARD - Complete IDS System Launcher
Starts all components: Bridge API, Live Engine, and opens Dashboard
"""

import subprocess
import time
import webbrowser
import sys
import os

def main():
    print("🚀 STARTING COMPLETE IDS DASHBOARD SYSTEM")
    print("=" * 60)

    # Check if we're in the right directory
    required_files = ['bridge.py', 'live_ips_engine.py', 'dashboard.html']
    for file in required_files:
        if not os.path.exists(file):
            print(f"❌ Required file not found: {file}")
            return

    print("✅ All required files found")

    # Start Bridge API (Flask backend)
    print("\n🌐 Starting Bridge API (Flask backend)...")
    try:
        bridge_process = subprocess.Popen(
            [sys.executable, 'bridge.py'],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True
        )
        print("✅ Bridge API started (PID: {})".format(bridge_process.pid))
        print("   📡 API available at: http://127.0.0.1:5000")
    except Exception as e:
        print(f"❌ Failed to start Bridge API: {e}")
        return

    # Wait for API to start
    print("⏳ Waiting for API to initialize...")
    time.sleep(3)

    # Check if API is running
    if bridge_process.poll() is not None:
        print("❌ Bridge API failed to start")
        output, errors = bridge_process.communicate()
        print("API output:", output)
        print("API errors:", errors)
        return

    print("✅ Bridge API is running")

    # Start Live IPS Engine
    print("\n🛡️ Starting Live IPS Engine...")
    try:
        engine_process = subprocess.Popen(
            [sys.executable, 'live_ips_engine.py'],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True
        )
        print("✅ Live IPS Engine started (PID: {})".format(engine_process.pid))
    except Exception as e:
        print(f"❌ Failed to start IPS Engine: {e}")
        bridge_process.terminate()
        return

    # Wait for engine to start
    print("⏳ Waiting for IPS Engine to initialize...")
    time.sleep(5)

    # Check if engine is running
    if engine_process.poll() is not None:
        print("❌ IPS Engine failed to start")
        output, errors = engine_process.communicate()
        print("Engine output:", output)
        print("Engine errors:", errors)
        bridge_process.terminate()
        return

    print("✅ IPS Engine is running")

    # Open dashboard in browser
    print("\n🌐 Opening Dashboard in browser...")
    dashboard_path = os.path.abspath('dashboard.html')
    dashboard_url = f'file://{dashboard_path}'
    try:
        webbrowser.open(dashboard_url)
        print("✅ Dashboard opened in browser")
        print(f"   📱 Dashboard URL: {dashboard_url}")
    except Exception as e:
        print(f"⚠️ Could not open browser automatically: {e}")
        print(f"   Please manually open: {dashboard_url}")

    print("\n" + "="*60)
    print("🎉 COMPLETE IDS SYSTEM IS NOW RUNNING!")
    print("="*60)
    print("📊 Components Status:")
    print("   ✅ Bridge API: http://127.0.0.1:5000")
    print("   ✅ Live IPS Engine: Running")
    print("   ✅ Dashboard: Opened in browser")
    print()
    print("🎯 How to use:")
    print("   1. Dashboard shows live attack detections")
    print("   2. Click attack buttons to trigger simulations")
    print("   3. Watch real-time alerts appear")
    print()
    print("🛑 To stop: Close this terminal (will stop all processes)")
    print("="*60)

    try:
        # Keep running and monitor processes
        while True:
            if bridge_process.poll() is not None:
                print("❌ Bridge API stopped unexpectedly")
                break
            if engine_process.poll() is not None:
                print("❌ IPS Engine stopped unexpectedly")
                break
            time.sleep(2)

    except KeyboardInterrupt:
        print("\n🛑 Shutting down all components...")

    finally:
        # Clean shutdown
        print("🔄 Terminating processes...")
        engine_process.terminate()
        bridge_process.terminate()

        try:
            engine_process.wait(timeout=5)
            bridge_process.wait(timeout=5)
        except subprocess.TimeoutExpired:
            print("⚠️ Force killing processes...")
            engine_process.kill()
            bridge_process.kill()

        print("✅ All components stopped")
        print("👋 IDS System shutdown complete")

if __name__ == "__main__":
    main()