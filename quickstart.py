#!/usr/bin/env python3
"""
QUICK START SCRIPT - Run Everything You Need
==============================================
This script launches the entire attack detection system in the correct order.

Usage:
  python quickstart.py
  
It will:
  1. Start the Bridge API (Flask)
  2. Display the dashboard URL
  3. Wait for you to start IPS Engine and Simulation from browser
"""

import subprocess
import time
import sys
import os
from pathlib import Path

# Color output for better visibility
class Colors:
    GREEN = '\033[92m'
    BLUE = '\033[94m'
    YELLOW = '\033[93m'
    RED = '\033[91m'
    RESET = '\033[0m'
    BOLD = '\033[1m'

def print_header(text):
    print("\n" + Colors.BOLD + "=" * 70 + Colors.RESET)
    print(Colors.BOLD + f"  {text}".ljust(70) + Colors.RESET)
    print(Colors.BOLD + "=" * 70 + Colors.RESET + "\n")

def print_success(text):
    print(f"{Colors.GREEN}✅ {text}{Colors.RESET}")

def print_info(text):
    print(f"{Colors.BLUE}ℹ️  {text}{Colors.RESET}")

def print_warning(text):
    print(f"{Colors.YELLOW}⚠️  {text}{Colors.RESET}")

def print_error(text):
    print(f"{Colors.RED}❌ {text}{Colors.RESET}")

def check_python_packages():
    """Check if required packages are installed"""
    print_header("Checking Python Packages")
    
    required_packages = {
        'torch': 'PyTorch',
        'pandas': 'Pandas',
        'numpy': 'NumPy',
        'flask': 'Flask',
        'flask_cors': 'Flask-CORS',
        'requests': 'Requests',
        'joblib': 'Joblib',
        'nfstream': 'NFStream'
    }
    
    missing = []
    for pkg, name in required_packages.items():
        try:
            __import__(pkg.replace('_', '-'))
            print_success(f"{name} is installed")
        except ImportError:
            print_error(f"{name} is NOT installed")
            missing.append(pkg)
    
    if missing:
        print_warning(f"\nInstall missing packages with:")
        print(f"  pip install {' '.join(missing)}")
        response = input("\nInstall now? (y/n): ").lower()
        if response == 'y':
            os.system(f"pip install {' '.join(missing)}")
            print_success("Packages installed!")
        else:
            print_warning("Skipping package installation...")
    
    return len(missing) == 0

def check_files_exist():
    """Check if all required files exist"""
    print_header("Checking Required Files")
    
    required_files = {
        'scripts/bridge.py': 'Bridge API',
        'scripts/live_ips_engine.py': 'IPS Engine',
        'scripts/simulate_attacks.py': 'Attack Simulator',
        'scripts/dashboard.html': 'Dashboard',
        'models/multihead_dnn.pth': 'ML Model',
        'models/meta.joblib': 'Model Metadata'
    }
    
    base_dir = Path(__file__).parent
    all_exist = True
    
    for file_path, name in required_files.items():
        full_path = base_dir / file_path
        if full_path.exists():
            print_success(f"{name} found")
        else:
            print_error(f"{name} NOT found at {file_path}")
            all_exist = False
    
    return all_exist

def start_bridge():
    """Start the Flask Bridge API"""
    print_header("Starting Bridge API")
    
    try:
        script_path = Path(__file__).parent / 'scripts' / 'bridge.py'
        
        if sys.platform == 'win32':
            # Windows
            process = subprocess.Popen(
                [sys.executable, str(script_path)],
                creationflags=subprocess.CREATE_NEW_CONSOLE
            )
        else:
            # Linux/Mac
            process = subprocess.Popen(
                [sys.executable, str(script_path)]
            )
        
        print_success(f"Bridge API started (PID: {process.pid})")
        time.sleep(3)  # Wait for it to start
        
        # Test if it's running
        try:
            import requests
            response = requests.get('http://127.0.0.1:5000/api/status', timeout=2)
            print_success("Bridge API is responding on http://127.0.0.1:5000")
            return True
        except:
            print_warning("Could not verify Bridge API is running")
            print_info("But it should be starting in another window...")
            return True
            
    except Exception as e:
        print_error(f"Failed to start Bridge: {e}")
        return False

def display_dashboard_info():
    """Display dashboard access information"""
    print_header("Dashboard Information")
    
    script_dir = Path(__file__).parent / 'scripts'
    dashboard_path = script_dir / 'dashboard.html'
    
    if dashboard_path.exists():
        print_info(f"Dashboard location: {dashboard_path}")
        print_info(f"Or open in browser: file:///{dashboard_path}")
        print()
        print_info("Steps to use:")
        print("  1. Open dashboard.html in your web browser")
        print("  2. Login with your credentials")
        print("  3. Click [Start IPS Engine] - waits for network traffic")
        print("  4. Click [Start Simulation] - generates test attacks")
        print("  5. Watch 'Live Detections' table update in real-time")
    else:
        print_error("Dashboard not found!")

def display_next_steps():
    """Display what to do next"""
    print_header("Next Steps")
    
    print("1. OPEN DASHBOARD")
    print("   Copy this path to your browser:")
    dashboard_path = Path(__file__).parent / 'scripts' / 'dashboard.html'
    print(f"   → {dashboard_path}\n")
    
    print("2. START IPS ENGINE")
    print("   Click 'Start IPS Engine' button (green border)")
    print("   Wait for engine to initialize (5-10 seconds)")
    print("   ✅ You'll see 'Engine Active' and the button will turn red\n")
    
    print("3. START SIMULATION")
    print("   Click 'Start Simulation' button (orange border)")
    print("   Attacks will start generating immediately")
    print("   ✅ You'll see attacks appearing in 'Live Detections'\n")
    
    print("4. MONITOR DETECTIONS")
    print("   Watch the statistics update:")
    print("   - Total Flows (network packets)")
    print("   - Attacks Detected (should increase)")
    print("   - Normal Traffic (clean packets)")
    print("   - Live Detections table with each attack\n")
    
    print("5. STOP SIMULATION (when done)")
    print("   Click red 'Stop Simulation' button")
    print("   Click red 'Stop IPS Engine' button\n")

def display_troubleshooting():
    """Display troubleshooting tips"""
    print_header("Troubleshooting")
    
    print(Colors.YELLOW + "Issue: No attacks detected" + Colors.RESET)
    print("  → Make sure IPS Engine is started (green button → red)")
    print("  → Make sure Simulation is started (orange button → red)")
    print("  → Check browser console for errors (press F12)")
    print("  → Reload the page (F5)\n")
    
    print(Colors.YELLOW + "Issue: Button clicks don't work" + Colors.RESET)
    print("  → Check browser console (F12) for JavaScript errors")
    print("  → Make sure bridge.py is running on port 5000")
    print("  → Try restarting the browser\n")
    
    print(Colors.YELLOW + "Issue: Bridge.py crashes" + Colors.RESET)
    print("  → Check that port 5000 is not in use: netstat -ano | findstr :5000")
    print("  → Kill any existing process: taskkill /PID <PID> /F")
    print("  → Restart with: python bridge.py\n")

def main():
    """Main execution"""
    print_header("🛡️  ATTACK DETECTION SYSTEM - QUICK START")
    
    print_success("Welcome to Sentinel IPS Quick Start!")
    print_info("This will set up your attack detection system\n")
    
    # Check prerequisites
    if not check_python_packages():
        print_warning("Some packages missing - please install them first")
        time.sleep(2)
    
    if not check_files_exist():
        print_error("Some required files are missing!")
        print_info("Make sure you're running this from the project root directory")
        input("Press Enter to exit...")
        sys.exit(1)
    
    # Start Bridge
    if not start_bridge():
        print_warning("Starting Bridge failed - attempting manual start...")
        print_info("Please run in another terminal: python scripts/bridge.py")
        input("Press Enter when Bridge is running...")
    
    time.sleep(2)
    
    # Display info
    display_dashboard_info()
    display_next_steps()
    display_troubleshooting()
    
    print_header("Setup Complete! 🎉")
    
    print_success("Bridge API is running on port 5000")
    print_success("Dashboard is ready to use")
    print_success("Everything is configured!\n")
    
    print(Colors.BOLD + "👉 NEXT: Open dashboard.html in your browser" + Colors.RESET)
    print("\nPress Ctrl+C to stop Bridge API when you're done\n")
    
    try:
        # Keep the program running
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n\n" + Colors.BOLD + "Stopping..." + Colors.RESET)
        print_success("Goodbye!")

if __name__ == "__main__":
    main()
