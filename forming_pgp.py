import json
import base64

from dir import KEYRING_FILE, MESSAGES_DIR
from encryption import *
from compression import compress_message_to_hex
from signing import sign_message

"""
def find_key_by_name(key_type, name):
    with open(KEYRING_FILE, "r", encoding="utf-8") as file:
        keyring = json.load(file)

    if key_type == "private":
        keys = keyring["private_keys"]
    else:
        keys = keyring["public_keys"]

    for key in keys:
        if key["name"].lower() == name.lower():
            return key

    return None
"""

"""
def create_signed_message_file():
    message = input("Unesi poruku koju Nera šalje Kristini: ")

    nera_private_key = find_key_by_name("private", "Nera")

    if nera_private_key is None:
        print("Greška: prvo moraš napraviti ključeve za Neru.")
        return

    password = input("Unesi lozinku za Nerin privatni ključ: ")

    try:
        signature = sign_message(
            message=message,
            private_key_path=nera_private_key["path"],
            password=password
        )

        #signature_base64 = base64.b64encode(signature).decode("utf-8")

        pgp_message = {
            "sender": "Nera",
            "sender_email": "nera@gmail.com",
            "receiver": "Kristina",
            "receiver_email": "kristina@gmail.com",
            "signed": True,
            "encrypted": False,
            "compressed": False,
            "radix64": False,
            "hash": "SHA-1",
            "message": message,
            "signature": signature
        }

        file_path = MESSAGES_DIR / "potpisana_poruka.pgp"

        with open(file_path, "w", encoding="utf-8") as file:
            json.dump(pgp_message, file, indent=4, ensure_ascii=False)

        print("Potpisana PGP poruka je sačuvana.")
        print("Fajl:", file_path)

    except Exception:
        print("Greška: pogrešna lozinka ili problem sa privatnim ključem.")

"""

def create_pgp_file(message, receiver_id, sender_id, algorithm_choice, radixChossen, potpisChossen, compresionChossen):
    receiver_id = receiver_id.strip()
    sender_id = sender_id.strip()

    receive_public_key = find_key_by_id("public", receiver_id)
    sender_private_key = find_key_by_id("private", sender_id)

    signed = False
    compressed = False
    radix64 = False
    signature_text = None
    encrypted = False

    if receive_public_key is None:
        print("Greška: ne postoji javni ključ primaoca za dati receiver_id.")
        return

    if sender_private_key is None:
        print("Greška: ne postoji privatni ključ pošiljaoca za dati sender_id.")
        return

    # 1. POTPIS
    if potpisChossen == "1":
        password = input("Unesi svoju lozinku: ")

        signature = sign_message(
            message=message,
            private_key_path=sender_private_key["path"],
            password=password
        )

        signed = True

        if radixChossen == "1":
            signature_text = base64.b64encode(signature).decode("utf-8")
        else:
            signature_text = signature.hex()

    # 2. KOMPRESIJA
    if compresionChossen == "1":
        message = compress_message_to_hex(message)
        compressed = True

    # 3. ENKRIPCIJA
    if algorithm_choice == "1":
        ciphertext, encrypted_session_key, iv = encrypt_message_aes128(
            message,
            receive_public_key["path"]
        )
        algorithm_name = "AES128"
        encrypted = True

    elif algorithm_choice == "2":
        ciphertext, encrypted_session_key, iv = encrypt_message_triple_des(
            message,
            receive_public_key["path"]
        )
        algorithm_name = "TripleDES"
        encrypted = True

    else:
        print("Greška: nepoznat algoritam.")
        return

    # 4. RADIX-64 ILI HEX
    if radixChossen == "1":
        radix64 = True
        ciphertext_text = base64.b64encode(ciphertext).decode("utf-8")
        encrypted_session_key_text = base64.b64encode(encrypted_session_key).decode("utf-8")
        iv_text = base64.b64encode(iv).decode("utf-8")
    else:
        ciphertext_text = ciphertext.hex()
        encrypted_session_key_text = encrypted_session_key.hex()
        iv_text = iv.hex()

    # 5. PGP PORUKA
    pgp_message = {
        "sender_id": sender_private_key["key_id"],
        "receiver_id": receive_public_key["key_id"],

        "sender_name": sender_private_key["name"],
        "sender_email": sender_private_key["email"],

        "receiver_name": receive_public_key["name"],
        "receiver_email": receive_public_key["email"],

        "signed": signed,
        "encrypted": encrypted,
        "compressed": compressed,
        "radix64": radix64,

        "algorithm": algorithm_name,

        "hash": "SHA-1" if signed else None,
        "signature": signature_text,

        "ciphertext": ciphertext_text,
        "encrypted_session_key": encrypted_session_key_text,
        "iv": iv_text
    }

    file_path = MESSAGES_DIR / "poruka.pgp"

    with open(file_path, "w", encoding="utf-8") as file:
        json.dump(pgp_message, file, indent=4, ensure_ascii=False)

    print("PGP poruka je sačuvana.")
    print("Fajl:", file_path)


def find_key_by_id(key_type, key_id):
    with open(KEYRING_FILE, "r", encoding="utf-8") as file:
        keyring = json.load(file)

    if key_type == "private":
        keys = keyring["private_keys"]
    else:
        keys = keyring["public_keys"]

    for key in keys:
        if key.get("key_id", "").lower() == key_id.lower():
            return key

    return None

"""
def create_encrypted_message_file():
    message = input("Unesi poruku koju Nera enkriptuje za Kristinu: ")

    kristina_public_key = find_key_by_name("public", "Kristina")

    if kristina_public_key is None:
        print("Greška: prvo moraš napraviti javni ključ za Kristinu.")
        return

    print("\nIzaberi simetrični algoritam:")
    print("1. AES128")
    print("2. TripleDES")

    algorithm_choice = input("Algoritam: ")

    print("Da li zelite radix-64: ")
    print("1. DA")
    print("2. NE")
    radixChossen = input()

    if algorithm_choice == "1":
        ciphertext, encrypted_session_key, iv = encrypt_message_aes128(
            message,
            kristina_public_key["path"]
        )
        algorithm_name = "AES128"

    elif algorithm_choice == "2":
        ciphertext, encrypted_session_key, iv = encrypt_message_triple_des(
            message,
            kristina_public_key["path"]
        )
        algorithm_name = "TripleDES"

    else:
        print("Nepoznat algoritam.")
        return

    if radixChossen == "1":
        pgp_message = {
            "sender": "Nera",
            "sender_email": "nera@gmail.com",
            "receiver": "Kristina",
            "receiver_email": "kristina@gmail.com",
            "signed": False,
            "encrypted": True,
            "compressed": False,
            "radix64": True,
            "algorithm": algorithm_name,
            "ciphertext": base64.b64encode(ciphertext).decode("utf-8"),
            "encrypted_session_key": base64.b64encode(encrypted_session_key).decode("utf-8"),
            "iv": base64.b64encode(iv).decode("utf-8")
        }
    else:
        pgp_message = {
            "sender": "Nera",
            "sender_email": "nera@gmail.com",
            "receiver": "Kristina",
            "receiver_email": "kristina@gmail.com",
            "signed": False,
            "encrypted": True,
            "compressed": False,
            "radix64": False,
            "algorithm": algorithm_name,
            "ciphertext": ciphertext.hex(),
            "encrypted_session_key": encrypted_session_key.hex(),
            "iv": iv.hex()
        }

    file_path = MESSAGES_DIR / "enkriptovana_poruka.pgp"

    with open(file_path, "w", encoding="utf-8") as file:
        json.dump(pgp_message, file, indent=4, ensure_ascii=False)

    print("\nEnkriptovana PGP poruka je sačuvana.")
    print("Fajl:", file_path)
"""