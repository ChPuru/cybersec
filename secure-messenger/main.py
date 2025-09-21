from e2ee_client import Client
from termcolor import colored

def print_header(title: str):
    print(colored("\n" + "="*50, "cyan"))
    print(colored(f" {title}", "cyan"))
    print(colored("="*50, "cyan"))

def main():
    """
    Simulates an end-to-end encrypted conversation between Alice and Bob.
    """
    print_header("1. Initialization")
    
    # Each client creates their own private/public key pair independently.
    alice = Client("Alice")
    bob = Client("Bob")
    print(f"[*] {alice.name} and {bob.name} have generated their key pairs.")

    print_header("2. Public Key Exchange (over an insecure channel)")
    
    # In a real app, a server would relay these keys.
    # The keys themselves are public, so it doesn't matter if they are intercepted.
    alice_public_key_bytes = alice.get_public_key_bytes()
    bob_public_key_bytes = bob.get_public_key_bytes()
    print(f"[*] {alice.name} sends her public key to {bob.name}.")
    print(f"[*] {bob.name} sends his public key to {alice.name}.")

    print_header("3. Shared Secret Generation (occurs locally)")
    
    # Alice generates the shared secret using her private key and Bob's public key.
    alice.generate_shared_secret(bob_public_key_bytes)
    
    # Bob generates the shared secret using his private key and Alice's public key.
    bob.generate_shared_secret(alice_public_key_bytes)
    
    print(f"[*] {alice.name} has derived the shared secret.")
    print(f"[*] {bob.name} has derived the shared secret.")
    
    # Verify that they both derived the exact same key, without ever sharing it.
    if alice.shared_key == bob.shared_key:
        print(colored("[SUCCESS] The derived shared keys match!", "green"))
    else:
        print(colored("[FAILURE] The derived shared keys DO NOT match!", "red"))

    print_header("4. Secure Communication")
    
    # --- Alice sends a message to Bob ---
    message_from_alice = "Hi Bob, this is a secret message!"
    print(f"\n{alice.name} wants to send: '{message_from_alice}'")
    
    # Alice encrypts the message with the shared key
    encrypted_by_alice = alice.encrypt_message(message_from_alice)
    print(f"{alice.name} encrypts it into ciphertext: {encrypted_by_alice.hex()}")
    
    # Bob receives the ciphertext and decrypts it with the same shared key
    decrypted_by_bob = bob.decrypt_message(encrypted_by_alice)
    print(f"{bob.name} decrypts it back to plaintext: '{decrypted_by_bob}'")
    
    if message_from_alice == decrypted_by_bob:
        print(colored("[SUCCESS] The message was decrypted correctly!", "green"))
    else:
        print(colored("[FAILURE] The message was NOT decrypted correctly!", "red"))

    # --- Bob sends a reply to Alice ---
    message_from_bob = "Hello Alice! I received your secret loud and clear."
    print(f"\n{bob.name} wants to send: '{message_from_bob}'")
    
    # Bob encrypts his reply
    encrypted_by_bob = bob.encrypt_message(message_from_bob)
    print(f"{bob.name} encrypts it into ciphertext: {encrypted_by_bob.hex()}")
    
    # Alice decrypts Bob's reply
    decrypted_by_alice = alice.decrypt_message(encrypted_by_bob)
    print(f"{alice.name} decrypts it back to plaintext: '{decrypted_by_alice}'")

    if message_from_bob == decrypted_by_alice:
        print(colored("[SUCCESS] The reply was decrypted correctly!", "green"))
    else:
        print(colored("[FAILURE] The reply was NOT decrypted correctly!", "red"))

if __name__ == "__main__":
    main()