from cryptography.hazmat.primitives.asymmetric import x25519
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.kdf.hkdf import HKDF
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.backends import default_backend
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
import os

class Client:
    def __init__(self, name: str):
        self.name = name
        # 1. Generate a private key for this client. This is kept secret.
        self.private_key = x25519.X25519PrivateKey.generate()
        # 2. Generate a corresponding public key. This can be shared freely.
        self.public_key = self.private_key.public_key()
        self.shared_key = None
        self.aes_key = None

    def get_public_key_bytes(self) -> bytes:
        """Serializes the public key to bytes to be 'sent' to the other client."""
        return self.public_key.public_bytes(
            encoding=serialization.Encoding.Raw,
            format=serialization.PublicFormat.Raw
        )

    def generate_shared_secret(self, peer_public_key_bytes: bytes):
        """
        Generates the shared secret using our private key and the peer's public key.
        This is the core of the Diffie-Hellman exchange.
        """
        # Load the peer's public key from bytes
        peer_public_key = x25519.X25519PublicKey.from_public_bytes(peer_public_key_bytes)
        
        # 3. Combine our private key and their public key to create the shared secret
        self.shared_key = self.private_key.exchange(peer_public_key)
        
        # 4. Derive a usable AES key from the shared secret.
        # It's bad practice to use the raw shared key directly for encryption.
        hkdf = HKDF(
            algorithm=hashes.SHA256(),
            length=32,  # 32 bytes = 256 bits for AES-256
            salt=None,
            info=b'e2ee-messenger-key',
            backend=default_backend()
        )
        self.aes_key = hkdf.derive(self.shared_key)

    def encrypt_message(self, plaintext: str) -> bytes:
        """Encrypts a message using the derived AES key."""
        if not self.aes_key:
            raise Exception("Shared secret not established yet. Cannot encrypt.")
        
        aesgcm = AESGCM(self.aes_key)
        nonce = os.urandom(12)  # AES-GCM requires a 12-byte nonce
        ciphertext = aesgcm.encrypt(nonce, plaintext.encode('utf-8'), None)
        
        # The nonce must be sent along with the ciphertext to be able to decrypt
        return nonce + ciphertext

    def decrypt_message(self, encrypted_message: bytes) -> str:
        """Decrypts a message using the derived AES key."""
        if not self.aes_key:
            raise Exception("Shared secret not established yet. Cannot decrypt.")
            
        # Extract the nonce and the actual ciphertext
        nonce = encrypted_message[:12]
        ciphertext = encrypted_message[12:]
        
        aesgcm = AESGCM(self.aes_key)
        plaintext_bytes = aesgcm.decrypt(nonce, ciphertext, None)
        
        return plaintext_bytes.decode('utf-8')