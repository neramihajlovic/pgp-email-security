from cryptography.hazmat.primitives.asymmetric import padding
from cryptography.hazmat.primitives import hashes, serialization


def load_private_key(private_key_path, password):
    with open(private_key_path, "rb") as file:
        private_key_data = file.read()

    private_key = serialization.load_pem_private_key(
        private_key_data,
        password=password.encode("utf-8")
    )

    return private_key

def load_public_key(public_key_path):
    with open(public_key_path, "rb") as file:
        public_key_data = file.read()

    public_key = serialization.load_pem_public_key(public_key_data)

    return public_key

def sign_message(message, private_key_path, password):
    private_key = load_private_key(private_key_path, password)

    message_bytes = message.encode("utf-8")

    signature = private_key.sign(
        message_bytes,
        padding.PKCS1v15(),
        hashes.SHA1()
    )

    return signature

def verify_signature(message, signature, public_key_path):
    public_key = load_public_key(public_key_path)

    message_bytes = message.encode("utf-8")

    try:
        public_key.verify(
            signature,
            message_bytes,
            padding.PKCS1v15(),
            hashes.SHA1()
        )
        return True
    except Exception:
        return False