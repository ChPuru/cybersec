import socket
from threading import Thread, Lock
from queue import Queue
from utils import logger

print_lock = Lock()

def scan_subdomain(domain: str, subdomain: str):
    """
    Tries to resolve the IP address for a constructed subdomain.
    """
    full_domain = f"{subdomain}.{domain}"
    try:
        # If gethostbyname succeeds, the subdomain exists
        socket.gethostbyname(full_domain)
        with print_lock:
            logger.success(f"Subdomain found: {full_domain}")
    except socket.error:
        # This means the subdomain could not be resolved, so we pass
        pass

def worker(q: Queue, domain: str):
    """Worker thread to pull subdomains from the queue."""
    while not q.empty():
        subdomain = q.get()
        scan_subdomain(domain, subdomain)
        q.task_done()

def run(domain: str, wordlist_path: str, threads: int = 20):
    """
    Main function to run the subdomain scanner.
    """
    logger.info(f"Starting subdomain scan on {domain}...")
    
    q = Queue()
    try:
        with open(wordlist_path, "r") as f:
            for line in f:
                q.put(line.strip())
    except FileNotFoundError:
        logger.error(f"Wordlist not found at: {wordlist_path}")
        return

    for _ in range(threads):
        thread = Thread(target=worker, args=(q, domain))
        thread.daemon = True
        thread.start()
        
    q.join()
    logger.info("Subdomain scan finished.")