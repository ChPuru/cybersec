import argparse
import socket
from utils import logger
from modules import port_scanner, subdomain_scanner, web_recon

def main():
    parser = argparse.ArgumentParser(description="Automated Recon Toolkit")
    parser.add_argument("-t", "--target", dest="target", help="Target domain or IP address", required=True)
    parser.add_argument("--no-ports", dest="scan_ports", action="store_false", help="Do not scan for open ports")
    parser.add_argument("--no-subdomains", dest="scan_subdomains", action="store_false", help="Do not scan for subdomains")
    parser.add_argument("--no-dirs", dest="scan_dirs", action="store_false", help="Do not scan for web directories")
    
    # Set defaults to True
    parser.set_defaults(scan_ports=True, scan_subdomains=True, scan_dirs=True)

    args = parser.parse_args()
    target = args.target

    logger.info(f"Starting reconnaissance on target: {target}")

    # Resolve IP for port scanning
    try:
        target_ip = socket.gethostbyname(target)
        logger.info(f"Target IP resolved to: {target_ip}")
    except socket.gaierror:
        logger.error(f"Could not resolve host: {target}. Exiting.")
        return

    if args.scan_ports:
        port_scanner.run(host=target_ip)

    if args.scan_subdomains:
        subdomain_scanner.run(domain=target, wordlist_path="wordlists/common_subdomains.txt")

    if args.scan_dirs:
        web_recon.run(domain=target, wordlist_path="wordlists/common_dirs.txt")

    logger.info("Reconnaissance complete.")

if __name__ == "__main__":
    main()