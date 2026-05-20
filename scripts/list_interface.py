# list_interfaces_fixed.py
from scapy.all import *
from scapy.interfaces import IFACES, get_if_list, get_working_if

print("=== Scapy Basic Interface List (get_if_list()) ===")
print(get_if_list())

print("\n=== Current Working/Default Interface ===")
print("Default iface:", conf.iface)
print("Working iface:", get_working_if())

print("\n=== Full Interfaces Details from IFACES ===")
print(IFACES.show())   # இது human-readable table print பண்ணும்

print("\n=== Manual Loop through IFACES ===")
for name, iface in IFACES.items():
    print(f"Interface Name: {name}")
    print(f"  Description/HW: {iface.description or 'N/A'}")
    print(f"  MAC: {iface.mac or 'N/A'}")
    print(f"  IP: {iface.ip or 'N/A'}")
    print(f"  GUID/Path: {iface.pcap_name or 'N/A'}")  # இதான் \Device\NPF_{GUID}
    print("-" * 70)