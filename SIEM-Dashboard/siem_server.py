from flask import Flask, render_template, request, jsonify
from flask_socketio import SocketIO
from datetime import datetime
from termcolor import colored

app = Flask(__name__)
socketio = SocketIO(app)

# Simple rule engine: keywords that trigger an alert
ALERT_KEYWORDS = ["failed", "denied", "error", "attack", "suspicious"]

def check_for_alert(log_message: str) -> bool:
    """Checks if a log message contains any alert keywords."""
    for keyword in ALERT_KEYWORDS:
        if keyword in log_message.lower():
            return True
    return False

@app.route('/')
def index():
    """Serves the main dashboard page."""
    return render_template('index.html')

@app.route('/log', methods=['POST'])
def receive_log():
    """
    Receives a log entry, broadcasts it, checks for alerts,
    and broadcasts alerts if necessary.
    """
    log_data = request.json
    
    # Add a timestamp to the log
    log_data['timestamp'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    
    # Print to server console
    print(colored(f"LOG RECEIVED: {log_data}", "cyan"))
    
    # Broadcast the new log to all connected clients
    socketio.emit('new_log', log_data)
    
    # Check if the log triggers an alert
    if check_for_alert(log_data.get('message', '')):
        print(colored(f"ALERT TRIGGERED: {log_data}", "red"))
        socketio.emit('new_alert', log_data)
        
    return jsonify({"status": "success"}), 200

if __name__ == '__main__':
    print("Starting SIEM server on http://127.0.0.1:5000")
    socketio.run(app, host='0.0.0.0', port=5000)