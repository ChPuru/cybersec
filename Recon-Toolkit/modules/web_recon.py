import requests
from threading import Thread, Lock
from queue import Queue
from utils import logger

print_lock = Lock()

def check_directory(url: str, directory: str):
    """
    Checks if a directory or file exists on the target URL.
    """
    full_url = f"{url}/{directory}"
    try:
        res = requests.get(full_url, timeout=3, headers={'User-Agent': 'Recon-Toolkit/1.0'})
        # We are interested in anything that is NOT a 404 Not Found
        if res.status_code != 404:
            with print_lock:
                logger.success(f"Directory found: {full_url} [Status: {res.status_code}]")
    except requests.exceptions.RequestException:
        pass

def worker(q: Queue, url: str):
    """Worker thread to pull directories from the queue."""
    while not q.empty():
        directory = q.get()
        check_directory(url, directory)
        q.task_done()

def run(domain: str, wordlist_path: str, threads: int = 20):
    """
    Main function to run the web directory scanner.
    """
    # Ensure we are working with a proper URL
    if not domain.startswith("http"):
        url = f"http://{domain}"
    else:
        url = domain
        
    logger.info(f"Starting directory scan on {url}...")
    
    q = Queue()
    try:
        with open(wordlist_path, "r") as f:
            for line in f:
                q.put(line.strip())
    except FileNotFoundError:
        logger.error(f"Wordlist not found at: {wordlist_path}")
        return

    for _ in range(threads):
        thread = Thread(target=worker, args=(q, url))
        thread.daemon = True
        thread.start()
        
    q.join()
    logger.info("Directory scan finished.")