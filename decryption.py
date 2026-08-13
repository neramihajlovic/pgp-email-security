from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.primitives import padding as symmetric_padding
from cryptography.hazmat.primitives.asymmetric import padding as asymmetric_padding
from cryptography.hazmat.primitives import hashes

from signing import load_public_key, load_private_key

def decrypt_message_aes128(ciphertext, session_key, iv):
    cipher = Cipher(
        algorithms.AES128(session_key),
        modes.CFB(iv)
    )
    decryptor = cipher.decryptor()
    message_bytes = decryptor.update(ciphertext) + decryptor.finalize()
    message = message_bytes.decode("utf-8")

    return message


def decrypt_message_triple_des(ciphertext, session_key, iv):
    cipher = Cipher(
        algorithms.TripleDES(session_key),
        modes.CFB(iv)
    )
    decryptor = cipher.decryptor()
    message_bytes = decryptor.update(ciphertext) + decryptor.finalize()
    message = message_bytes.decode("utf-8")

    return message

def decrypt_session_key(encrypted_session_key, private_key_path, password):
    private_key = load_private_key(private_key_path, password)
    session_key = private_key.decrypt(
        encrypted_session_key,
        asymmetric_padding.OAEP(
            mgf=asymmetric_padding.MGF1(algorithm=hashes.SHA1()),
            algorithm=hashes.SHA1(),
            label=None
        )
    )

    return session_key