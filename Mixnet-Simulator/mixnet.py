import random
import pickle
from cryptography.hazmat.primitives.asymmetric import rsa, padding
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
import os

class MixNode:
    def __init__(self, name: str, batch_size: int):
        self.name = name
        self.batch_size = batch_size
        self.private_key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
        self.public_key = self.private_key.public_key()
        self.inbox = []

    def receive_message(self, message):
        """Receives a message and adds it to the inbox."""
        self.inbox.append(message)

    def is_batch_ready(self):
        """Checks if the inbox is full."""
        return len(self.inbox) >= self.batch_size

    def process_batch(self):
        """Decrypts one layer from each message, shuffles, and returns the inner messages."""
        if not self.is_batch_ready():
            return []

        decrypted_payloads = []
        for message in self.inbox:
            # Decrypt the AES key with the node's private RSA key
            encrypted_aes_key, nonce, encrypted_payload = message
            aes_key = self.private_key.decrypt(
                encrypted_aes_key,
                padding.OAEP(mgf=padding.MGF1(algorithm=hashes.SHA256()), algorithm=hashes.SHA256(), label=None)
            )
            # Use the AES key to decrypt the main payload
            aesgcm = AESGCM(aes_key)
            payload_bytes = aesgcm.decrypt(nonce, encrypted_payload, None)
            decrypted_payloads.append(payload_bytes)
        
        # Clear the inbox after processing
        self.inbox = []
        
        # CRITICAL STEP: Shuffle the decrypted payloads
        random.shuffle(decrypted_payloads)
        
        return decrypted_payloads

class Client:
    def create_message(self, message: str, recipient: str, path: list):
        """
        Creates a layered, encrypted message for the mixnet path.
        'path' is a list of MixNode public keys.
        """
        # The innermost payload is for the final recipient
        current_payload = pickle.dumps(("recipient", (recipient, message.encode('utf-8'))))
        
        # Loop backwards through the path, wrapping each layer
        for public_key in reversed(path):
            aes_key = AESGCM.generate_key(bit_length=256)
            aesgcm = AESGCM(aes_key)
            nonce = os.urandom(12)
            
            aes_ciphertext = aesgcm.encrypt(nonce, current_payload, None)
            encrypted_aes_key = public_key.encrypt(
                aes_key,
                padding.OAEP(mgf=padding.MGF1(algorithm=hashes.SHA256()), algorithm=hashes.SHA256(), label=None)
            )
            
            # The new payload is the encrypted package for the next outer layer
            current_payload = pickle.dumps(("next_node", (encrypted_aes_key, nonce, aes_ciphertext)))
            
        # The final payload is just the encrypted package, not wrapped in a tuple
        _, final_package = pickle.loads(current_payload)
        return final_package