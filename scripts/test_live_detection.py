#!/usr/bin/env python3
"""
TEST SCRIPT - Verify Live Attack Detection Works
===============================================
This script tests that your live IPS engine can detect simulated attacks.

Steps:
1. Run this test script
2. In another terminal, run: python live_ips_engine.py
3. Watch for attack detections in the live engine terminal
"""

import subprocess
import time
import sys
import os

def test_attack_detection():
    """Test that attacks are detected by the live engine"""
    print("=" * 70)
    print("🧪 ATTACK DETECTION TEST")
    print("=" * 70)
    print("This will simulate attacks and check if live_ips_engine.py detects them")
    print()

    # Start the live IPS engine in background
    print("🚀 Starting live_ips_engine.py...")
    try:
        engine_process = subprocess.Popen(
            [sys.executable, 'live_ips_engine.py'],
            cwd=os.path.dirname(__file__),
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True
        )
        print("✅ Live IPS engine started")
        time.sleep(5)  # Wait for engine to initialize

    except Exception as e:
        print(f"❌ Failed to start live engine: {e}")
        return False

    # Now run a quick attack simulation
    print("\n🎯 Running quick attack simulation...")
    try:
        attack_process = subprocess.Popen(
            [sys.executable, 'simulate_attacks.py'],
            cwd=os.path.dirname(__file__),
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True
        )

        # Let it run for 30 seconds to generate some attacks
        time.sleep(30)

        # Stop the attack simulation
        attack_process.terminate()
        try:
            attack_process.wait(timeout=5)
        except subprocess.TimeoutExpired:
            attack_process.kill()

        print("✅ Attack simulation completed")

    except Exception as e:
        print(f"❌ Failed to run attack simulation: {e}")
        engine_process.terminate()
        return False

    # Check if engine detected attacks
    print("\n🔍 Checking detection results...")
    time.sleep(5)  # Give time for final processing

    # Stop the engine
    engine_process.terminate()
    try:
        engine_process.wait(timeout=5)
    except subprocess.TimeoutExpired:
        engine_process.kill()

    # Get output from engine
    stdout, stderr = engine_process.communicate()

    # Analyze results
    attack_detected = False
    attack_types = []

    for line in stdout.split('\n'):
        if 'ATTACK' in line and ('Fuzzers' in line or 'Exploits' in line or 'Reconnaissance' in line or 'DoS' in line):
            attack_detected = True
            # Extract attack type
            if 'Fuzzers' in line:
                attack_types.append('Fuzzers')
            elif 'Exploits' in line:
                attack_types.append('Exploits')
            elif 'Reconnaissance' in line:
                attack_types.append('Reconnaissance')
            elif 'DoS' in line:
                attack_types.append('DoS')

    print("\n" + "=" * 70)
    print("📊 TEST RESULTS")
    print("=" * 70)

    if attack_detected:
        print("✅ SUCCESS: Attacks were detected!")
        print(f"   Detected attack types: {', '.join(set(attack_types))}")
        print("   Live IPS engine is working correctly")
        return True
    else:
        print("❌ FAILURE: No attacks were detected")
        print("   Check that both scripts are using the same network interface")
        print("   Make sure simulate_attacks.py is sending to 127.0.0.1:8888")
        return False

def main():
    """Main test function"""
    print("Testing live attack detection system...")
    print("Make sure you're in the scripts directory")
    print()

    success = test_attack_detection()

    print("\n" + "=" * 70)
    if success:
        print("🎉 TEST PASSED - Your system is working!")
        print("   You can now run both scripts manually:")
        print("   Terminal 1: python live_ips_engine.py")
        print("   Terminal 2: python simulate_attacks.py")
    else:
        print("🔧 TEST FAILED - Need to fix configuration")
        print("   Check network interface settings")
        print("   Verify both scripts are targeting localhost")
    print("=" * 70)

if __name__ == "__main__":
    main()