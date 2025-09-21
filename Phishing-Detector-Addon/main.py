from termcolor import colored
from detector import PhishingDetector
from report_handler import ReportHandler

def print_verdict(verdict: str, score: int, reasons: list):
    """Prints a formatted verdict based on the analysis."""
    color = "white"
    if verdict == "SAFE":
        color = "green"
    elif verdict == "SUSPICIOUS":
        color = "yellow"
    elif verdict == "PHISHING":
        color = "red"

    print(colored("\n--- Analysis Complete ---", "cyan"))
    print(f"Verdict: {colored(verdict, color, attrs=['bold'])}")
    print(f"Risk Score: {score}")
    if reasons:
        print("Reasons:")
        for reason in reasons:
            print(colored(f"  - {reason}", "yellow"))
    print(colored("-------------------------", "cyan"))

def main():
    reporter = ReportHandler()
    
    print(colored("Phishing Detection & Reporting Tool", "cyan", attrs=['bold']))
    print("Enter a URL to analyze, or type 'exit' to quit.")
    print("\n--- Example URLs to Test ---")
    print("Safe:       https://www.google.com")
    print("Suspicious: http://123.45.67.89/login.html")
    print("Phishing:   https://login.microsoft.com.security-update.net/verify-account")
    print("----------------------------\n")

    while True:
        url_to_check = input("Enter URL: ").strip()
        if url_to_check.lower() == 'exit':
            break
        if not url_to_check:
            continue

        detector = PhishingDetector(url_to_check)
        verdict, score, reasons = detector.analyze()
        print_verdict(verdict, score, reasons)

        if verdict in ["SUSPICIOUS", "PHISHING"]:
            report_choice = input("Would you like to report this URL? (y/n): ").lower()
            if report_choice == 'y':
                reporter.send_report(url_to_check, f"Detected as {verdict} with score {score}.")

if __name__ == "__main__":
    main()