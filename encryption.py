import os
from cryptography.hazmat.primitives.asymmetric import padding as asymmetric_padding
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.primitives import hashes

from signing import load_public_key


def encrypt_message_aes128(message, recipient_public_key_path):
    session_key = os.urandom(16)
    iv = os.urandom(16)
    message_bytes = message.encode("utf-8")
    cipher = Cipher(
        algorithms.AES128(session_key),
        modes.CFB(iv)
    )
    encryptor = cipher.encryptor()
    ciphertext = encryptor.update(message_bytes) + encryptor.finalize()
    encrypted_session_key = encrypt_session_key(
        session_key=session_key,
        public_key_path=recipient_public_key_path
    )

    return ciphertext, encrypted_session_key, iv

def encrypt_message_triple_des(message, recipient_public_key_path):
    session_key = os.urandom(24)
    iv = os.urandom(8)
    message_bytes = message.encode("utf-8")
    cipher = Cipher(
        algorithms.TripleDES(session_key),
        modes.CFB(iv)
    )
    encryptor = cipher.encryptor()
    ciphertext = encryptor.update(message_bytes) + encryptor.finalize()
    encrypted_session_key = encrypt_session_key(
        session_key=session_key,
        public_key_path=recipient_public_key_path
    )
    return ciphertext, encrypted_session_key, iv


def encrypt_session_key(session_key, public_key_path):
    public_key = load_public_key(public_key_path)
    encrypted_session_key = public_key.encrypt(
        session_key,
        asymmetric_padding.OAEP(
            mgf=asymmetric_padding.MGF1(algorithm=hashes.SHA1()),
            algorithm=hashes.SHA1(),
            label=None
        )
    )

    return encrypted_session_key

