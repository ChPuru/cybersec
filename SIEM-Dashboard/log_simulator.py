import requests
import random
import time
import json

SIEM_ENDPOINT = "http://127.0.0.1:5000/log"

# Sample log messages for simulation
LOG_MESSAGES = [
    "User 'admin' successfully logged in.",
    "User 'guest' successfully logged in.",
    "Failed login attempt for user 'root'.",
    "Access denied for user 'guest' to '/etc/shadow'.",
    "Service 'sshd' started successfully.",
    "Suspicious outbound connection detected from 10.0.2.15.",
    "Firewall rule updated to allow port 8080.",
    "Error: Database connection timed out.",
    "Potential SQL injection attack detected from IP 192.168.1.101.",
    "User 'john' changed their password."
]

# Sample source IPs
SOURCE_IPS = ["192.168.1.101", "10.0.2.15", "172.16.31.5", "203.0.113.25"]

def generate_log():
    """Generates a single random log entry."""
    return {
        "source_ip": random.choice(SOURCE_IPS),
        "message": random.choice(LOG_MESSAGES)
    }

def main():
    """Main loop to send logs to the SIEM server."""
    print("Starting log simulator. Press Ctrl+C to stop.")
    while True:
        try:
            log = generate_log()
            print(f"Sending log: {log}")
            requests.post(SIEM_ENDPOINT, json=log)
            
            # Wait for a random interval before sending the next log
            time.sleep(random.uniform(0.5, 3.0))
        except requests.exceptions.ConnectionError:
            print("Error: Could not connect to SIEM server. Is it running?")
            time.sleep(5)
        except KeyboardInterrupt:
            print("\nSimulator stopped.")
            break

if __name__ == "__main__":
    main()