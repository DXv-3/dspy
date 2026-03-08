import os
import secrets
from typing import Optional
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2


class EncryptionService:
    def __init__(self, password: Optional[str] = None, salt: Optional[bytes] = None):
        self.salt = salt or secrets.token_bytes(16)
        self.key = self._derive_key(password or "", self.salt)
        self.cipher = Fernet(self.key)

    def _derive_key(self, password: str, salt: bytes) -> bytes:
        kdf = PBKDF2(
            algorithm=hashes.SHA256(),
            length=32,
            salt=salt,
            iterations=100000,
        )
        return kdf.derive(password.encode())

    def encrypt(self, plaintext: str) -> str:
        return self.cipher.encrypt(plaintext.encode()).decode()

    def decrypt(self, ciphertext: str) -> str:
        return self.cipher.decrypt(ciphertext.encode()).decode()

    @staticmethod
    def generate_salt() -> bytes:
        return secrets.token_bytes(16)


def create_encryption(password: str, salt: Optional[bytes] = None) -> EncryptionService:
    return EncryptionService(password, salt)
