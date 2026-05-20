#!/usr/bin/env python3
"""
🎯 MANUAL ATTACK TRIGGER & DETECTION SCRIPT
This script lets you manually trigger attacks and see real-time detection
"""

import subprocess
import time
import sys
import os
import threading
from datetime import datetime

def run_attack_simulation(attack_type):
    """Run a specific attack simulation"""
    print(f"\n🚀 Triggering {attack_type.upper()} attack simulation...")

    # Map attack types to command line arguments
    attack_commands = {
        'fuzzer': 'python simulate_attacks.py --attack fuzzer',
        'exploit': 'python simulate_attacks.py --attack exploit',
        'recon': 'python simulate_attacks.py --attack recon',
        'dos': 'python simulate_attacks.py --attack dos',
        'all': 'python simulate_attacks.py --once'
    }

    try:
        cmd = attack_commands.get(attack_type, 'python simulate_attacks.py --once')
        result = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=60)

        if result.returncode == 0:
            print(f"✅ {attack_type.upper()} attack simulation completed!")
            print("📊 Check the live engine terminal for detection results")
            print("💡 Expected: ⚠️ ATTACK detected messages should appear")
        else:
            print(f"❌ Attack simulation failed: {result.stderr}")

    except subprocess.TimeoutExpired:
        print(f"⏰ {attack_type.upper()} simulation timed out (this is normal)")
        print("📊 Check if attacks were detected anyway")
    except Exception as e:
        print(f"❌ Error running attack: {e}")

def show_menu():
    """Show the interactive menu"""
    print("\n" + "="*60)
    print("🎯 MANUAL ATTACK TRIGGER & DETECTION SYSTEM")
    print("="*60)
    print("Make sure live_ips_engine.py is running in another terminal!")
    print()
    print("Choose attack type to trigger:")
    print("1. 🔍 Fuzzer Attack (40 packets)")
    print("2. 💥 Exploit Attack (80 packets)")
    print("3. 🕵️  Reconnaissance Attack (140 packets)")
    print("4. 🌊 DoS Attack (350 packets)")
    print("5. 🔄 Run All Attacks (one cycle)")
    print("6. 📊 Show Status")
    print("7. ❌ Exit")
    print()
    print("Expected detection in live engine:")
    print("• Fuzzer: 25+ packets → ⚠️ ATTACK detected")
    print("• Exploit: 60+ packets → ⚠️ ATTACK detected")
    print("• Recon: 100+ packets → ⚠️ ATTACK detected")
    print("• DoS: 300+ packets → ⚠️ ATTACK detected")
    print("="*60)

def main():
    print("🎯 MANUAL ATTACK TRIGGER SYSTEM")
    print("This lets you manually generate attacks and see live detection")
    print()

    # Check if scripts exist
    if not os.path.exists('live_ips_engine.py'):
        print("❌ live_ips_engine.py not found!")
        return

    if not os.path.exists('simulate_attacks.py'):
        print("❌ simulate_attacks.py not found!")
        return

    print("✅ Both scripts found - ready to trigger attacks!")
    print("💡 TIP: Start live_ips_engine.py in another terminal first")
    print()

    while True:
        show_menu()

        try:
            choice = input("Enter your choice (1-7): ").strip()

            if choice == '1':
                run_attack_simulation('fuzzer')
                input("\nPress Enter to continue...")

            elif choice == '2':
                run_attack_simulation('exploit')
                input("\nPress Enter to continue...")

            elif choice == '3':
                run_attack_simulation('recon')
                input("\nPress Enter to continue...")

            elif choice == '4':
                run_attack_simulation('dos')
                input("\nPress Enter to continue...")

            elif choice == '5':
                print("\n🚀 Running ALL attack types in sequence...")
                attacks = ['fuzzer', 'exploit', 'recon', 'dos']
                for attack in attacks:
                    run_attack_simulation(attack)
                    time.sleep(2)  # Brief pause between attacks
                input("\n✅ All attacks completed! Press Enter to continue...")

            elif choice == '6':
                print("\n📊 SYSTEM STATUS:")
                print("• Live Engine: Should be running in another terminal")
                print("• Attack Scripts: Ready to trigger")
                print("• Detection: Check live engine output for ⚠️ ATTACK messages")
                print("• Dashboard: Open dashboard.html for visual alerts")
                input("\nPress Enter to continue...")

            elif choice == '7':
                print("\n👋 Exiting manual attack trigger system")
                break

            else:
                print("❌ Invalid choice. Please enter 1-7.")
                time.sleep(2)

        except KeyboardInterrupt:
            print("\n\n👋 Exiting...")
            break
        except Exception as e:
            print(f"❌ Error: {e}")
            time.sleep(2)

if __name__ == "__main__":
    main()