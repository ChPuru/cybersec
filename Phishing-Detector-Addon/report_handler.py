from termcolor import colored
from datetime import datetime

class ReportHandler:
    def send_report(self, url: str, reason: str):
        """
        Simulates sending a phishing report to a security team.
        In a real application, this would send an email or make an API call.
        """
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        print(colored("\n--- Submitting Phishing Report ---", "yellow"))
        print(f"Timestamp: {timestamp}")
        print(f"Reported URL: {url}")
        print(f"Reason: {reason}")
        print(colored("--- Report Sent Successfully ---", "green"))