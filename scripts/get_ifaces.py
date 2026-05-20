from scapy.all import conf

print("Scanning for network interfaces...")

try:
# conf.ifaces lists all interfaces in a cleaner way
    print(conf.ifaces)
except Exception as e:
    print(f"Error: {e}")
    print("Macha, make sure Npcap is installed and run as Admin!")