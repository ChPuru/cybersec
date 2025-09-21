from termcolor import colored
from threat_hunter import ThreatHunter

def print_report(anomalies):
    """Prints a formatted report of the findings."""
    print(colored("\n" + "="*70, "cyan"))
    print(colored("  Automated Threat Hunting Report", "cyan"))
    print(colored("="*70, "cyan"))

    if anomalies.empty:
        print(colored("[+] No anomalous activities detected.", "green"))
    else:
        print(colored(f"[!] Found {len(anomalies)} potential threats (anomalies):", "red"))
        for index, row in anomalies.iterrows():
            print(colored("\n--- Anomaly Detected ---", "yellow"))
            print(f"Reasoning:")
            if row['user_agent_frequency'] <= 2:
                print(colored(f"  - Rare User Agent: '{row['user_agent']}'", "red"))
            if row['request_length'] > 100:
                 print(colored(f"  - Unusually Long Request: {row['request_length']} characters", "red"))
            if ".." in row['request'] or "/etc/" in row['request']:
                 print(colored(f"  - Suspicious Pattern in Request: Potential LFI/directory traversal", "red"))
            
            print("Original Log Entry:")
            print(f"  {row['original_log'].strip()}")

    print(colored("\n" + "="*70, "cyan"))

def main():
    log_file = 'data/sample_logs.log'
    hunter = ThreatHunter(log_file)
    anomalous_logs = hunter.run()
    print_report(anomalous_logs)

if __name__ == "__main__":
    main()