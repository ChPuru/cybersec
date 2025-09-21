import time
import random
from termcolor import colored
from model_trainer import train_model
from live_monitor import LiveMonitor

def simulate_live_traffic(monitor: LiveMonitor):
    """
    Generates random network traffic samples and uses the monitor to classify them.
    """
    print(colored("\n" + "="*50, "cyan"))
    print(colored("  Starting Live Traffic Monitoring Simulation", "cyan"))
    print(colored("="*50, "cyan"))
    
    # Sample data points for simulation
    sample_traffic = [
        {'duration': 0, 'protocol_type': 'tcp', 'service': 'http', 'flag': 'SF', 'src_bytes': 181, 'dst_bytes': 5450, 'count': 2, 'srv_count': 2, 'serror_rate': 0.0, 'srv_serror_rate': 0.0, 'same_srv_rate': 1.0, 'diff_srv_rate': 0.0, 'dst_host_count': 9, 'dst_host_srv_count': 255, 'dst_host_same_srv_rate': 1.0, 'dst_host_diff_srv_rate': 0.0, 'dst_host_same_src_port_rate': 0.11},
        {'duration': 0, 'protocol_type': 'tcp', 'service': 'private', 'flag': 'S0', 'src_bytes': 0, 'dst_bytes': 0, 'count': 220, 'srv_count': 15, 'serror_rate': 1.0, 'srv_serror_rate': 1.0, 'same_srv_rate': 0.07, 'diff_srv_rate': 0.05, 'dst_host_count': 255, 'dst_host_srv_count': 15, 'dst_host_same_srv_rate': 0.06, 'dst_host_diff_srv_rate': 0.05, 'dst_host_same_src_port_rate': 0.0},
        {'duration': 0, 'protocol_type': 'udp', 'service': 'domain_u', 'flag': 'SF', 'src_bytes': 44, 'dst_bytes': 134, 'count': 2, 'srv_count': 2, 'serror_rate': 0.0, 'srv_serror_rate': 0.0, 'same_srv_rate': 1.0, 'diff_srv_rate': 0.0, 'dst_host_count': 255, 'dst_host_srv_count': 254, 'dst_host_same_srv_rate': 1.0, 'dst_host_diff_srv_rate': 0.01, 'dst_host_same_src_port_rate': 0.0},
        {'duration': 0, 'protocol_type': 'tcp', 'service': 'private', 'flag': 'REJ', 'src_bytes': 0, 'dst_bytes': 0, 'count': 1, 'srv_count': 1, 'serror_rate': 0.0, 'srv_serror_rate': 0.0, 'same_srv_rate': 1.0, 'diff_srv_rate': 0.0, 'dst_host_count': 255, 'dst_host_srv_count': 1, 'dst_host_same_srv_rate': 0.0, 'dst_host_diff_srv_rate': 1.0, 'dst_host_same_src_port_rate': 1.0}
    ]

    try:
        while True:
            new_traffic = random.choice(sample_traffic)
            prediction, probability = monitor.predict_traffic(new_traffic)
            
            confidence = max(probability) * 100
            
            if prediction == 'malicious':
                print(colored(f"[ALERT] Malicious traffic detected! (Confidence: {confidence:.2f}%) | Protocol: {new_traffic['protocol_type']}, Service: {new_traffic['service']}", "red"))
            else:
                print(colored(f"[OK] Benign traffic detected. (Confidence: {confidence:.2f}%) | Protocol: {new_traffic['protocol_type']}, Service: {new_traffic['service']}", "green"))
            
            time.sleep(random.uniform(1, 3))
    except KeyboardInterrupt:
        print(colored("\nMonitoring stopped.", "yellow"))

if __name__ == "__main__":
    # Step 1: Train the model
    train_model()
    
    # Step 2: Initialize the monitor with the trained model
    monitor = LiveMonitor()
    
    # Step 3: Start the live simulation
    if monitor.model:
        simulate_live_traffic(monitor)