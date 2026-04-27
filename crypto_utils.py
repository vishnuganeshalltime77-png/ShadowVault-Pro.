import base64
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.fernet import Fernet

def derive_key(password: str):
    """Turns your Master Password into a 256-bit encryption key."""
    # Salt adds a layer of protection against 'Rainbow Table' attacks
    salt = b'shadow_vault_salt_2026'
    kdf = PBKDF2HMAC(
        algorithm=hashes.SHA256(),
        length=32,
        salt=salt,
        iterations=480000, # Industry standard to slow down brute-force
    )
    key = base64.urlsafe_b64encode(kdf.derive(password.encode()))
    return Fernet(key)

def encrypt_data(data_string, password):
    """Scrambles the JSON data into encrypted ciphertext."""
    fernet = derive_key(password)
    return fernet.encrypt(data_string.encode()).decode()

def decrypt_data(encrypted_string, password):
    """Unscrambles the ciphertext back into a readable JSON string."""
    fernet = derive_key(password)
    return fernet.decrypt(encrypted_string.encode()).decode()