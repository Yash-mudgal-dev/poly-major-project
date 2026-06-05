import os
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2
from cryptography.hazmat.backends import default_backend
import base64
from typing import Tuple


class EncryptionService:
    """Simple encryption service for messages using Fernet (symmetric encryption)"""

    def __init__(self, master_key: str = None):
        """
        Initialize encryption service.
        If no master_key is provided, it will be generated from environment.
        """
        if master_key is None:
            master_key = os.getenv("ENCRYPTION_MASTER_KEY", "default-key-change-in-production")
        
        self.master_key = master_key.encode()
        self.backend = default_backend()

    def _derive_key(self, salt: bytes = None) -> Tuple[bytes, bytes]:
        """Derive a key from the master key using PBKDF2"""
        if salt is None:
            salt = os.urandom(16)
        
        kdf = PBKDF2(
            algorithm=hashes.SHA256(),
            length=32,
            salt=salt,
            iterations=100000,
            backend=self.backend
        )
        
        key = base64.urlsafe_b64encode(kdf.derive(self.master_key))
        return key, salt

    def encrypt_message(self, message: str) -> str:
        """
        Encrypt a message and return base64 encoded string
        Format: base64(salt + iv + ciphertext)
        """
        try:
            # Derive key and salt
            key, salt = self._derive_key()
            
            # Create cipher
            fernet = Fernet(key)
            
            # Encrypt message
            ciphertext = fernet.encrypt(message.encode())
            
            # Combine salt and ciphertext for storage
            encrypted_data = salt + ciphertext
            
            # Return as base64 string
            return base64.b64encode(encrypted_data).decode('utf-8')
        
        except Exception as e:
            raise Exception(f"Encryption failed: {str(e)}")

    def decrypt_message(self, encrypted_message: str) -> str:
        """
        Decrypt a message from base64 encoded string
        """
        try:
            # Decode from base64
            encrypted_data = base64.b64decode(encrypted_message.encode('utf-8'))
            
            # Extract salt (first 16 bytes) and ciphertext
            salt = encrypted_data[:16]
            ciphertext = encrypted_data[16:]
            
            # Derive the same key using the same salt
            key, _ = self._derive_key(salt)
            
            # Create cipher and decrypt
            fernet = Fernet(key)
            plaintext = fernet.decrypt(ciphertext).decode('utf-8')
            
            return plaintext
        
        except Exception as e:
            raise Exception(f"Decryption failed: {str(e)}")


# Singleton instance
_encryption_service = None


def get_encryption_service(master_key: str = None) -> EncryptionService:
    """Get or create encryption service"""
    global _encryption_service
    if _encryption_service is None:
        _encryption_service = EncryptionService(master_key)
    return _encryption_service
