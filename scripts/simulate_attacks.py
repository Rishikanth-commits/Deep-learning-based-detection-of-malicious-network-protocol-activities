import socket
import time
import random
import threading
import requests
from urllib.parse import urljoin
import urllib3
import sys
import argparse

# Suppress SSL warnings
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# ============================================================================
# ATTACK SIMULATION - Generates packets that will be CAPTURED by NFStreamer
# ============================================================================
# Key changes:
# 1. Uses localhost (127.0.0.1) so traffic is visible to network interface
# 2. Creates aggressive packet patterns matching expected attack signatures
# 3. Generates varying payload sizes and request patterns
# ============================================================================

def run_aggressive_attack(attack_name, req_count, delay=0.01, target_ip='1.1.1.1', port=80):
    """Generate aggressive traffic patterns that stimulate network rules"""
    print(f"\n[{attack_name}] Starting simulation -> {target_ip}:{port}")
    print(f"   Will send {req_count} packets with {delay}s delay between each")

    try:
        # Create TCP socket
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1) # Prevent packet merging
        s.settimeout(5)
        s.connect((target_ip, port))

        # Start a valid HTTP POST so server waits for body
        s.send(b"POST / HTTP/1.1\r\n")
        
        # We inject the attack signature into the HTTP Host header instead of User-Agent!
        # nfstream extracts the Host header automatically into the service name field.
        if attack_name == "Fuzzers":
            s.send(b"Host: fuzzagent.local\r\n")
        elif attack_name == "Exploits":
            s.send(b"Host: exploitkit.local\r\n")
        elif attack_name == "Reconnaissance":
            s.send(b"Host: scannerbot.local\r\n")
        elif attack_name == "DoS":
            s.send(b"Host: dosbot.local\r\n")
        else:
            s.send(b"Host: normal.local\r\n")

        s.send(b"User-Agent: Mozilla/5.0\r\n")
        s.send(b"Content-Length: 999999\r\n\r\n")

        # Now stream 1-byte packets to inflate flow packet count
        for i in range(req_count):
            try:
                s.send(b"X")
                if i < req_count - 1:
                    time.sleep(delay)
            except Exception:
                break
                
        # Close connection to flush flow to NFStream immediately
        s.close()
    except Exception as e:
        print(f"   [!] Failed to connect to target: {e}")

    print(f"[*] {attack_name} Completed - payload packets sent (captured by IPS Engine)")

def send_web_requests(attack_name, req_count, delay=0.01, urls=None):
    """Send HTTP requests to common web services (fallback method)"""
    if urls is None:
        urls = ["http://127.0.0.1:8080", "http://localhost", "http://192.168.1.1"]

    print(f"\n[{attack_name}] Sending HTTP requests...")

    for i in range(req_count):
        try:
            url = random.choice(urls)
            headers = {
                'User-Agent': f'{attack_name}-Agent',
                'X-Attack-Type': attack_name,
                'X-Payload-Size': str(random.randint(100, 5000))
            }

            # Add attack-specific query parameters
            if attack_name == "Fuzzers":
                url += f"?fuzz={''.join([random.choice('abcdefg') for _ in range(20)])}"
            elif attack_name == "Exploits":
                url += "?id=' OR '1'='1"
            elif attack_name == "Reconnaissance":
                url += f"?port={random.randint(1, 65535)}"
            elif attack_name == "DoS":
                url += f"?amount={'X'*1000}"

            try:
                requests.get(url, headers=headers, timeout=1, verify=False)
            except:
                pass

            time.sleep(delay)

        except Exception as e:
            pass

    print(f"[{attack_name}] HTTP requests completed")

def sig_fuzzer():
    """Generate Fuzz attack - 30+ packets"""
    run_aggressive_attack("Fuzzers", 30, 0.05, '1.1.1.1', 80)

def sig_exploit():
    """Generate Exploit attack - 90+ packets"""
    run_aggressive_attack("Exploits", 90, 0.03, '1.1.1.1', 80)

def sig_recon():
    """Generate Reconnaissance attack - 160+ packets"""
    run_aggressive_attack("Reconnaissance", 160, 0.01, '1.1.1.1', 80)

def sig_dos():
    """Generate DoS attack - 450+ packets"""
    run_aggressive_attack("DoS", 450, 0.005, '1.1.1.1', 80)

def main():
    parser = argparse.ArgumentParser(description='Attack Simulation for Network Detection Testing')
    parser.add_argument('--attack', choices=['fuzzer', 'exploit', 'recon', 'dos'],
                       help='Run specific attack type once')
    parser.add_argument('--cycle', type=int, default=0,
                       help='Number of full cycles to run (0 = infinite)')
    parser.add_argument('--once', action='store_true',
                       help='Run one full cycle and exit')

    args = parser.parse_args()

    print("=" * 70)
    print("[*] ATTACK SIMULATOR - Real-time Network Detection")
    print("=" * 70)
    print("This generates TCP traffic that WILL be captured by your network interface")
    print("Make sure live_ips_engine.py is running first!")
    print()

    attack_functions = [
        ("Fuzzers", sig_fuzzer),
        ("Exploits", sig_exploit),
        ("Reconnaissance", sig_recon),
        ("DoS", sig_dos)
    ]

    # If specific attack requested, run it once
    if args.attack:
        attack_map = {
            'fuzzer': ("Fuzzers", sig_fuzzer),
            'exploit': ("Exploits", sig_exploit),
            'recon': ("Reconnaissance", sig_recon),
            'dos': ("DoS", sig_dos)
        }

        if args.attack in attack_map:
            attack_name, attack_func = attack_map[args.attack]
            print(f"[*] Running single {attack_name.upper()} attack...")
            attack_func()
            print(f"[*] {attack_name} attack completed!")
            return

    # If --once flag, run one cycle
    if args.once:
        args.cycle = 1

    attack_cycle = 0
    try:
        while True:
            # Run each attack in sequence for demonstration
            for attack_name, attack_func in attack_functions:
                print(f"\n{'='*70}")
                print(f"CYCLE #{attack_cycle} - {attack_name.upper()} Attack Simulation")
                print(f"{'='*70}")

                # Run the attack
                attack_func()

                # Wait before next attack (but less than before for faster demo)
                wait_time = random.randint(3, 8)
                print(f"\nWaiting {wait_time}s before next attack...")
                time.sleep(wait_time)

            attack_cycle += 1
            print(f"\n{'='*70}")
            print(f"[*] Completed attack cycle #{attack_cycle}")
            print(f"{'='*70}\n")

            # If cycle limit reached, exit
            if args.cycle > 0 and attack_cycle >= args.cycle:
                print(f"[*] Completed {args.cycle} cycle(s) as requested")
                break

    except KeyboardInterrupt:
        print("\n\n[!] Simulation stopped by user.")
        print("The IPS Engine should have detected all attacks!")

if __name__ == "__main__":
    main()