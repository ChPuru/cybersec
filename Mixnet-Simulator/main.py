from termcolor import colored
from mixnet import MixNode, Client
import pickle

def print_header(title):
    print(colored("\n" + "="*70, "cyan"))
    print(colored(f" {title}", "cyan"))
    print(colored("="*70, "cyan"))

def main():
    # --- 1. Network Setup ---
    print_header("1. Initializing the Mix Network")
    BATCH_SIZE = 3
    
    # Create a path of mix nodes
    mix_nodes = [
        MixNode(name="Node-A", batch_size=BATCH_SIZE),
        MixNode(name="Node-B", batch_size=BATCH_SIZE),
        MixNode(name="Node-C", batch_size=BATCH_SIZE)
    ]
    node_path_keys = [node.public_key for node in mix_nodes]
    print(f"[*] Network created with {len(mix_nodes)} nodes and a batch size of {BATCH_SIZE}.")

    # --- 2. Clients Create and Send Messages ---
    print_header("2. Clients Create and Send Messages to the First Node")
    clients = [Client(), Client(), Client()]
    messages_to_send = [
        ("Alice", "The eagle flies at midnight."),
        ("Bob", "The package has been delivered."),
        ("Charlie", "Meeting is at 0800 tomorrow.")
    ]
    
    final_recipient = "Mission Control"
    
    for i, client in enumerate(clients):
        sender, message_text = messages_to_send[i]
        print(f"[*] Client '{sender}' is creating a message for '{final_recipient}'.")
        encrypted_message = client.create_message(message_text, final_recipient, node_path_keys)
        # All clients send their message to the first node in the network
        mix_nodes[0].receive_message(encrypted_message)
    
    print(colored(f"\n[+] All {BATCH_SIZE} messages have been sent to {mix_nodes[0].name}.", "green"))

    # --- 3. The Mixing Cascade ---
    print_header("3. Simulating the Mixing Cascade")
    
    # Start the cascade with the messages in the first node's inbox
    messages_in_transit = mix_nodes[0].inbox
    
    for i, node in enumerate(mix_nodes):
        print(colored(f"\n--- Batch arrives at {node.name} ---", "yellow"))
        
        if not node.is_batch_ready():
            print(f"[!] {node.name} is waiting for more messages...")
            continue
            
        print(f"[*] {node.name} has a full batch and begins processing...")
        
        # The node decrypts and shuffles the batch
        processed_payloads = node.process_batch()
        print(f"[*] {node.name} has decrypted one layer and shuffled the batch.")
        
        # Prepare for the next hop
        if i < len(mix_nodes) - 1:
            next_node = mix_nodes[i+1]
            for payload in processed_payloads:
                # Unpickle to get the next encrypted package
                _, next_package = pickle.loads(payload)
                next_node.receive_message(next_package)
            print(f"[*] {node.name} has forwarded the shuffled messages to {next_node.name}.")
        else: # This is the final node
            final_messages = []
            for payload in processed_payloads:
                # Unpickle the final payload
                _, final_package = pickle.loads(payload)
                final_messages.append(final_package)
            print(f"[*] {node.name} is the final node and has decrypted the messages.")

    # --- 4. Final Recipient ---
    print_header("4. Messages Arrive at the Final Recipient")
    print(f"Recipient '{final_recipient}' received the following messages in a random order:")
    
    for recipient, message in final_messages:
        print(colored(f"  - Message: '{message.decode()}'", "green"))
        
    print("\n[SUCCESS] The messages were delivered anonymously. It's impossible to link the original sender to the final message.")

if __name__ == "__main__":
    main()