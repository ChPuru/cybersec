from termcolor import colored
from dvpn_network import Peer, Directory
import random

def print_header(title):
    print(colored("\n" + "="*70, "cyan"))
    print(colored(f" {title}", "cyan"))
    print(colored("="*70, "cyan"))

def main():
    # --- 1. Network Setup ---
    print_header("1. Initializing the Decentralized VPN Network")
    directory = Directory()
    
    # Create and register several peers
    peers = [
        Peer(name="Alice", ip_address="1.1.1.1"),
        Peer(name="Bob", ip_address="2.2.2.2"),
        Peer(name="Charlie", ip_address="3.3.3.3"),
        Peer(name="David", ip_address="4.4.4.4")
    ]
    for p in peers:
        directory.register_peer(p)

    # --- 2. Client Selects an Exit Node ---
    print_header("2. A Client Joins and Selects an Exit Node")
    
    # Let's assume Alice is the client
    client_peer = peers[0]
    print(f"[*] {client_peer.name} wants to browse the web anonymously.")
    
    # Alice queries the directory to find other peers
    available_exit_nodes = directory.get_available_peers(client_peer)
    print(f"[*] {client_peer.name} discovered {len(available_exit_nodes)} other peers to use as exit nodes.")
    
    # Alice randomly selects one to be her exit node
    if not available_exit_nodes:
        print(colored("No other peers available to act as an exit node.", "red"))
        return
        
    selected_exit_node = random.choice(available_exit_nodes)
    print(colored(f"[*] {client_peer.name} has chosen {selected_exit_node.name} as the exit node.", "green"))

    # --- 3. Simulate the Request ---
    print_header("3. Simulating the Secure Request")
    
    destination = "www.privacy-focused-website.com"
    client_peer.make_request(destination, selected_exit_node)

    print_header("4. Simulation Complete")

if __name__ == "__main__":
    main()