import random
from termcolor import colored

class Peer:
    def __init__(self, name: str, ip_address: str):
        self.name = name
        self.ip_address = ip_address

    def make_request(self, destination_url: str, exit_node: 'Peer'):
        """Simulates making a request through an exit node."""
        print(colored(f"\n--- {self.name} (Client) is making a request ---", "yellow"))
        print(f"Destination: {destination_url}")
        print(f"Selected Exit Node: {exit_node.name} ({exit_node.ip_address})")
        
        print("\nSimulated Traffic Flow:")
        # 1. The client sends encrypted traffic to the exit node.
        print(f"  1. {self.name} [{self.ip_address}] ---> (Encrypted Traffic) ---> {exit_node.name} [{exit_node.ip_address}]")
        
        # 2. The exit node decrypts the traffic and sends it to the final destination.
        print(f"  2. {exit_node.name} [{exit_node.ip_address}] ---> (Plaintext Traffic) ---> [{destination_url}]")
        
        print(colored("\nResult:", "green"))
        print(f"The destination website '{destination_url}' sees the request coming from {exit_node.ip_address}, not {self.ip_address}.")
        print("The client's real IP address is hidden.")

class Directory:
    def __init__(self):
        self.peers = {}

    def register_peer(self, peer: Peer):
        """Adds a peer to the network directory."""
        self.peers[peer.name] = peer
        print(f"[*] Peer '{peer.name}' ({peer.ip_address}) has joined the network.")

    def get_available_peers(self, exclude_peer: Peer):
        """Returns a list of all peers except the one requesting."""
        return [p for p in self.peers.values() if p.name != exclude_peer.name]