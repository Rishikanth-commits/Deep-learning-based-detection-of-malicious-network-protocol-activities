#!/usr/bin/env python3
"""
BIDIRECTIONAL TRAFFIC DEMO
==========================
This script demonstrates why we count bidirectional_packets instead of unidirectional.

Run this to see real network behavior!
"""

import socket
import time
import threading
from collections import defaultdict

# Global counters to track packets
packet_counts = defaultdict(lambda: {'sent': 0, 'received': 0, 'bidirectional': 0})

def packet_counter(direction, src_ip, dst_ip):
    """Count packets in both directions"""
    key = f"{src_ip} ↔ {dst_ip}"
    if direction == 'sent':
        packet_counts[key]['sent'] += 1
    elif direction == 'received':
        packet_counts[key]['received'] += 1
    packet_counts[key]['bidirectional'] = packet_counts[key]['sent'] + packet_counts[key]['received']

def simulate_tcp_connection(target_ip='127.0.0.1', port=8888, attack_type="Demo"):
    """Simulate a TCP connection and count packets"""
    print(f"\n[{attack_type}] Connecting to {target_ip}:{port}")

    try:
        # Create TCP socket
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(2)

        # 1. TCP Handshake - SYN packet (sent)
        packet_counter('sent', 'client', target_ip)
        print(f"   📤 SENT: SYN packet (handshake)")

        # Connect (this sends SYN and receives SYN-ACK)
        s.connect((target_ip, port))

        # 2. TCP Handshake - SYN-ACK received, ACK sent
        packet_counter('received', target_ip, 'client')  # SYN-ACK from server
        packet_counter('sent', 'client', target_ip)      # ACK to server
        print(f"   📥 RECEIVED: SYN-ACK (server response)")
        print(f"   📤 SENT: ACK (completing handshake)")

        # 3. Send attack data
        attack_data = f"GET /attack?type={attack_type} HTTP/1.1\r\nHost: {target_ip}\r\n\r\n".encode()

        for i in range(5):  # Send 5 packets
            s.sendall(attack_data)
            packet_counter('sent', 'client', target_ip)
            print(f"   📤 SENT: Attack data packet #{i+1}")

            # Receive response (if any)
            try:
                response = s.recv(1024)
                if response:
                    packet_counter('received', target_ip, 'client')
                    print(f"   📥 RECEIVED: Server response to packet #{i+1}")
            except:
                pass

            time.sleep(0.1)

        # 4. Close connection
        s.close()
        print(f"   ✅ {attack_type} attack completed")

    except Exception as e:
        print(f"   ❌ {attack_type} failed: {e}")

def demonstrate_bidirectional():
    """Show why bidirectional counting matters"""
    print("=" * 70)
    print("🔍 BIDIRECTIONAL PACKET COUNTING DEMO")
    print("=" * 70)
    print("This shows WHY we count bidirectional_packets, not just attacker packets")
    print()

    # Simulate different attack types
    attacks = [
        ("Fuzzers", 3),      # Small attack
        ("Exploits", 5),     # Medium attack
        ("DoS", 10)          # Large attack
    ]

    for attack_name, packet_count in attacks:
        print(f"\n🎯 Simulating {attack_name} attack...")
        simulate_tcp_connection(attack_type=attack_name)

        # Show packet counts
        key = "client ↔ 127.0.0.1"
        if key in packet_counts:
            sent = packet_counts[key]['sent']
            received = packet_counts[key]['received']
            bidirectional = packet_counts[key]['bidirectional']

            print(f"\n📊 PACKET COUNT ANALYSIS for {attack_name}:")
            print(f"   Attacker sent:     {sent} packets")
            print(f"   Server responded:  {received} packets")
            print(f"   BIDIRECTIONAL:     {bidirectional} packets")
            print(f"   Ratio:             {bidirectional/sent:.1f}x more traffic!")
            print(f"   Detection would see: {bidirectional} total packets")

    print("\n" + "=" * 70)
    print("🎯 KEY LESSON:")
    print("   Your attack sends N packets")
    print("   Network creates ~2N bidirectional packets")
    print("   IDS detects based on TOTAL network impact!")
    print("=" * 70)

if __name__ == "__main__":
    demonstrate_bidirectional()