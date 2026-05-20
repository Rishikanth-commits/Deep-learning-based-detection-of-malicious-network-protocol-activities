from nfstream import NFStreamer
import pandas as pd

print("🔍 Scanning for available network interfaces...")

# We use a non-existent name to force the library to show us the list
try:
    # On Windows, this often triggers an internal listing in the error message
    streamer = NFStreamer(source="list_all_interfaces_macha")
except Exception as e:
    print("\n--- Available Interface Info ---")
    print(str(e))
    print("--------------------------------")

print("\n💡 Note: If the list above is empty, ensure Npcap is installed in 'WinPcap compatibility mode'.")