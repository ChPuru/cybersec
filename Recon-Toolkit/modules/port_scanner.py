import socket
from threading import Thread, Lock
from queue import Queue
from utils import logger

# A thread lock to prevent race conditions when printing
print_lock = Lock()

# List of common ports to scan
COMMON_PORTS = [21, 22, 23, 25, 53, 80, 110, 111, 135, 139, 143, 443, 445, 993, 995, 1723, 3306, 3389, 5900, 8080]

def scan_port(host: str, port: int):
    """
    Scans a single port on the target host.
    """
    try:
        # Create a new socket
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        # Set a timeout to avoid waiting too long for a response
        socket.setdefaulttimeout(1)
        # Try to connect
        if s.connect_ex((host, port)) == 0:
            with print_lock:
                logger.success(f"Port {port} is open")
    except (socket.gaierror, socket.error):
        # Handle cases where the host is not resolvable or other socket errors
        with print_lock:
            logger.error(f"Couldn't connect to host {host}")
    finally:
        s.close()

def worker(q: Queue, host: str):
    """The worker thread function to pull ports from the queue and scan them."""
    while not q.empty():
        port = q.get()
        scan_port(host, port)
        q.task_done()

def run(host: str, threads: int = 20):
    """
    Main function to run the port scanner.
    """
    logger.info(f"Starting port scan on {host}...")
    
    q = Queue()
    for port in COMMON_PORTS:
        q.put(port)

    for _ in range(threads):
        thread = Thread(target=worker, args=(q, host))
        thread.daemon = True
        thread.start()

    q.join() # Wait for the queue to be empty
    logger.info("Port scan finished.")