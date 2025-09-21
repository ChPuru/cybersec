from termcolor import colored

def info(message: str):
    """Logs an informational message."""
    print(colored(f"[*] {message}", "blue"))

def success(message: str):
    """Logs a success message."""
    print(colored(f"[+] {message}", "green"))

def warning(message: str):
    """Logs a warning message."""
    print(colored(f"[!] {message}", "yellow"))

def error(message: str):
    """Logs an error message."""
    print(colored(f"[-] {message}", "red"))