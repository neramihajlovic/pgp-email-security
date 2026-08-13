import json
from datetime import datetime

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import rsa
from pathlib import Path

from dir import KEYRING_FILE, PUBLIC_KEYS_DIR, PRIVATE_KEYS_DIR


def current_time():
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")

"""def make_key_id(email): #od mejla pravi naziv fajla (koristi se samo za imenovanje .pem fajlova)
    return email.lower().replace("@", "_").replace(".", "_")"""



def make_key_id_from_pubkey(public_key):

    public_numbers = public_key.public_numbers()
    n = public_numbers.n

    last_64_bits = n % (2 ** 64)

    key_id_hex = format(last_64_bits, '016X')

    return key_id_hex


def load_keyring():
    with open(KEYRING_FILE, "r", encoding="utf-8") as file:
        return json.load(file)


def save_keyring(keyring):
    with open(KEYRING_FILE, "w", encoding="utf-8") as file:
        json.dump(keyring, file, indent=4, ensure_ascii=False)


def generate_key_pair(name, email, key_size, password):

    if key_size not in [1024, 2048]:
        print("Greška: veličina ključa mora biti 1024 ili 2048.")
        return

    if name == "" or email == "" or password == "":
        print("Greška: ime, email i lozinka su obavezni.")
        return

    private_key = rsa.generate_private_key(
        public_exponent=65537,
        key_size=key_size
    )

    public_key = private_key.public_key()

    key_id = make_key_id_from_pubkey(public_key)

    public_key_path = PUBLIC_KEYS_DIR / f"{key_id}_public.pem"
    private_key_path = PRIVATE_KEYS_DIR / f"{key_id}_private.pem"

    keyring = load_keyring()

    for key in keyring["public_keys"]:
        if key.get("key_id", "").lower() == key_id.lower():
            print("Greška: ključ sa ovim key_id već postoji u prstenu.")
            return

    private_pem = private_key.private_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PrivateFormat.PKCS8,
        encryption_algorithm=serialization.BestAvailableEncryption(
            password.encode("utf-8")
        )
    )

    public_pem = public_key.public_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PublicFormat.SubjectPublicKeyInfo
    )

    with open(private_key_path, "wb") as file:
        file.write(private_pem)

    with open(public_key_path, "wb") as file:
        file.write(public_pem)

    public_key_info = {
        "name": name,
        "email": email,
        "key_id": key_id,
        "type": "public",
        "key_size": key_size,
        "path": str(public_key_path),
        "created_at": current_time()
    }

    private_key_info = {
        "name": name,
        "email": email,
        "key_id": key_id,
        "type": "private",
        "key_size": key_size,
        "path": str(private_key_path),
        "created_at": current_time()
    }

    keyring["public_keys"].append(public_key_info)
    keyring["private_keys"].append(private_key_info)

    save_keyring(keyring)

    print("Ključevi su uspešno napravljeni.")
    print("Key ID:", key_id)
    print("Javni ključ:", public_key_path)
    print("Privatni ključ:", private_key_path)

def delete_key_pair(key_id):
    keyring = load_keyring()

    key_id = key_id.lower()

    public_keys_to_keep = []
    private_keys_to_keep = []

    deleted_public = False
    deleted_private = False

    for key in keyring["public_keys"]:
        if key.get("key_id", "").lower() == key_id:
            key_path = Path(key["path"])

            if key_path.exists():
                key_path.unlink() #brise fajl ako postoji

            deleted_public = True
        else:
            public_keys_to_keep.append(key)

    for key in keyring["private_keys"]:
        if key.get("key_id", "").lower() == key_id:
            key_path = Path(key["path"])

            if key_path.exists():
                key_path.unlink()

            deleted_private = True
        else:
            private_keys_to_keep.append(key)

    keyring["public_keys"] = public_keys_to_keep
    keyring["private_keys"] = private_keys_to_keep

    save_keyring(keyring)

    if deleted_public or deleted_private:
        print("Ključevi su uspešno obrisani.")
    else:
        print("Nisu pronađeni ključevi za taj email.")