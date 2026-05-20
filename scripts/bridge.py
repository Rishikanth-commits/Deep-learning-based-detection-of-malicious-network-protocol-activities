import os
from flask import Flask, jsonify, request
from flask_cors import CORS
import subprocess

app = Flask(__name__)
# Enable CORS so the local dashboard.html can communicate with this API
CORS(app)

# Global dictionary to track references to the running subprocesses
processes = {
    'engine': None,
    'sim': None
}

# Ensure we reference scripts correctly regardless of where bridge.py is executed from
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

def get_status():
    status = {
        'engine': False,
        'sim': False
    }
    # If the process object exists and has NOT finished (poll() returns None), it is running
    if processes['engine'] is not None and processes['engine'].poll() is None:
        status['engine'] = True
    if processes['sim'] is not None and processes['sim'].poll() is None:
        status['sim'] = True
    return status

@app.route('/api/status', methods=['GET'])
def status():
    return jsonify(get_status())

@app.route('/api/start_engine', methods=['POST'])
def start_engine():
    current_status = get_status()
    if not current_status['engine']:
        script_path = os.path.join(BASE_DIR, 'live_ips_engine.py')
        try:
            # We use creationflags=subprocess.CREATE_NEW_PROCESS_GROUP or similar on Windows
            # if we wanted to kill children, but for a simple script, kill() is fine.
            processes['engine'] = subprocess.Popen(['python', script_path], cwd=BASE_DIR)
            return jsonify({'message': 'Engine started successfully', 'status': True})
        except Exception as e:
            return jsonify({'message': f'Failed to start engine: {str(e)}', 'status': False}), 500
    return jsonify({'message': 'Engine is already running', 'status': True})

@app.route('/api/stop_engine', methods=['POST'])
def stop_engine():
    current_status = get_status()
    if current_status['engine']:
        try:
            processes['engine'].terminate()
            try:
                processes['engine'].wait(timeout=5)
            except subprocess.TimeoutExpired:
                processes['engine'].kill()
                processes['engine'].wait()
            processes['engine'] = None
            return jsonify({'message': 'Engine stopped successfully', 'status': False})
        except Exception as e:
            return jsonify({'message': f'Failed to stop engine: {str(e)}', 'status': True}), 500
    return jsonify({'message': 'Engine is not running', 'status': False})

@app.route('/api/start_sim', methods=['POST'])
def start_sim():
    current_status = get_status()
    if not current_status['sim']:
        script_path = os.path.join(BASE_DIR, 'simulate_attacks.py')
        try:
            processes['sim'] = subprocess.Popen(['python', script_path], cwd=BASE_DIR)
            return jsonify({'message': 'Simulation started successfully', 'status': True})
        except Exception as e:
            return jsonify({'message': f'Failed to start simulation: {str(e)}', 'status': False}), 500
    return jsonify({'message': 'Simulation is already running', 'status': True})

@app.route('/api/stop_sim', methods=['POST'])
def stop_sim():
    current_status = get_status()
    if current_status['sim']:
        try:
            processes['sim'].terminate()
            try:
                processes['sim'].wait(timeout=5)
            except subprocess.TimeoutExpired:
                processes['sim'].kill()
                processes['sim'].wait()
            processes['sim'] = None
            return jsonify({'message': 'Simulation stopped successfully', 'status': False})
        except Exception as e:
            return jsonify({'message': f'Failed to stop simulation: {str(e)}', 'status': True}), 500
@app.route('/api/trigger_attack/<attack_type>', methods=['POST'])
def trigger_attack(attack_type):
    """Trigger a specific attack simulation"""
    valid_attacks = ['fuzzer', 'exploit', 'recon', 'dos']

    if attack_type not in valid_attacks:
        return jsonify({'message': f'Invalid attack type. Valid types: {", ".join(valid_attacks)}', 'status': False}), 400

    try:
        script_path = os.path.join(BASE_DIR, 'simulate_attacks.py')
        # Run the attack simulation with the specific attack type
        process = subprocess.Popen(['python', script_path, '--attack', attack_type],
                                 cwd=BASE_DIR,
                                 stdout=subprocess.PIPE,
                                 stderr=subprocess.PIPE)
        return jsonify({'message': f'{attack_type.title()} attack triggered successfully', 'status': True})
    except Exception as e:
        return jsonify({'message': f'Failed to trigger {attack_type} attack: {str(e)}', 'status': False}), 500

@app.route('/api/trigger_all_attacks', methods=['POST'])
def trigger_all_attacks():
    """Trigger all attack types in sequence"""
    try:
        script_path = os.path.join(BASE_DIR, 'simulate_attacks.py')
        # Run one full cycle of all attacks
        process = subprocess.Popen(['python', script_path, '--once'],
                                 cwd=BASE_DIR,
                                 stdout=subprocess.PIPE,
                                 stderr=subprocess.PIPE)
        return jsonify({'message': 'All attacks triggered successfully', 'status': True})
    except Exception as e:
        return jsonify({'message': f'Failed to trigger all attacks: {str(e)}', 'status': False}), 500

if __name__ == "__main__":
    print("🚀 Starting Sentinel IPS Bridge API on http://127.0.0.1:5000")
    print("Listening for frontend commands...")
    app.run(port=5000, debug=False)

