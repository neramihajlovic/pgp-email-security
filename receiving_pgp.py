import json
import base64
from dir import MESSAGES_DIR
from decryption import decrypt_session_key, decrypt_message_aes128, decrypt_message_triple_des
from forming_pgp import find_key_by_id
from compression import decompress_message_from_hex
from signing import verify_signature
"""
def receive_signed_message_file():
    file_path = MESSAGES_DIR / "potpisana_poruka.pgp"

    if not file_path.exists():
        print("Greška: .pgp fajl ne postoji.")
        return

    with open(file_path, "r", encoding="utf-8") as file:
        pgp_message = json.load(file)

    if not pgp_message["signed"]:
        print("Poruka nije potpisana.")
        return

    sender = pgp_message["sender"]
    message = pgp_message["message"]
    signature = pgp_message["signature"]

    sender_public_key = find_key_by_name("public", sender)

    if sender_public_key is None:
        print("Greška: ne postoji javni ključ pošiljaoca.")
        return

    #signature = base64.b64decode(signature_base64.encode("utf-8"))

    is_valid = verify_signature(
        message=message,
        signature=signature,
        public_key_path=sender_public_key["path"]
    )

    print("\n=== PRIMLJENA PGP PORUKA ===")
    print("Pošiljalac:", pgp_message["sender"])
    print("Email pošiljaoca:", pgp_message["sender_email"])
    print("Primalac:", pgp_message["receiver"])
    print("Email primaoca:", pgp_message["receiver_email"])

    print("\nPoruka:")
    print(message)

    if is_valid:
        print("\nPotpis je VALIDAN.")
        print("Poruku je stvarno potpisala:", sender)
    else:
        print("\nPotpis NIJE validan.")
        print("Poruka je možda promenjena ili potpis nije od tog pošiljaoca.")

"""

def receive_pgp_file():
    file_path = MESSAGES_DIR / "potpisana_poruka.pgp"

    if not file_path.exists():
        print("Greška: .pgp poruka ne postoji.")
        return

    with open(file_path, "r", encoding="utf-8") as file:
        pgp_message = json.load(file)

    try:
        message = None
        signature_valid = None

        if pgp_message["encrypted"]:
            receiver_id = pgp_message["receiver_id"]

            receiver_private_key = find_key_by_id("private", receiver_id)

            if receiver_private_key is None:
                print("Greška: ne postoji privatni ključ za receiver_id:", receiver_id)
                return

            password = input("Unesi lozinku za privatni ključ primaoca: ")

            if pgp_message["radix64"]:
                ciphertext = base64.b64decode(
                    pgp_message["ciphertext"].encode("utf-8")
                )

                encrypted_session_key = base64.b64decode(
                    pgp_message["encrypted_session_key"].encode("utf-8")
                )

                iv = base64.b64decode(
                    pgp_message["iv"].encode("utf-8")
                )

            else:
                ciphertext = bytes.fromhex(pgp_message["ciphertext"])
                encrypted_session_key = bytes.fromhex(pgp_message["encrypted_session_key"])
                iv = bytes.fromhex(pgp_message["iv"])

            session_key = decrypt_session_key(
                encrypted_session_key=encrypted_session_key,
                private_key_path=receiver_private_key["path"],
                password=password
            )

            algorithm = pgp_message["algorithm"]

            if algorithm == "AES128":
                message = decrypt_message_aes128(
                    ciphertext=ciphertext,
                    session_key=session_key,
                    iv=iv
                )

            elif algorithm == "TripleDES":
                message = decrypt_message_triple_des(
                    ciphertext=ciphertext,
                    session_key=session_key,
                    iv=iv
                )

            else:
                print("Greška: nepoznat algoritam.")
                return

        else:
            message = pgp_message["message"]

            if pgp_message["radix64"]:
                message = base64.b64decode(
                    message.encode("utf-8")
                ).decode("utf-8")

        if pgp_message["compressed"]:
            message = decompress_message_from_hex(message)

        if pgp_message["signed"]:
            sender_id = pgp_message["sender_id"]

            sender_public_key = find_key_by_id("public", sender_id)

            if sender_public_key is None:
                print("Greška: ne postoji javni ključ za sender_id:", sender_id)
                return

            if pgp_message["radix64"]:
                signature = base64.b64decode(
                    pgp_message["signature"].encode("utf-8")
                )
            else:
                signature = bytes.fromhex(pgp_message["signature"])

            signature_valid = verify_signature(
                message=message,
                signature=signature,
                public_key_path=sender_public_key["path"]
            )

        """
        print("\n=== PRIMLJENA PGP PORUKA ===")

        print("Sender ID:", pgp_message.get("sender_id"))
        print("Receiver ID:", pgp_message.get("receiver_id"))

        if "sender_name" in pgp_message:
            print("Pošiljalac:", pgp_message["sender_name"])

        if "sender_email" in pgp_message:
            print("Email pošiljaoca:", pgp_message["sender_email"])

        if "receiver_name" in pgp_message:
            print("Primalac:", pgp_message["receiver_name"])

        if "receiver_email" in pgp_message:
            print("Email primaoca:", pgp_message["receiver_email"])

        print("Enkriptovana:", pgp_message["encrypted"])
        print("Potpisana:", pgp_message["signed"])
        print("Kompresovana:", pgp_message["compressed"])
        print("Radix64:", pgp_message["radix64"])

        if pgp_message["encrypted"]:
            print("Algoritam:", pgp_message["algorithm"])

        print("\nPoruka:")
        print(message)

       
        if pgp_message["signed"]:
            if signature_valid:
                print("\nPotpis je VALIDAN.")
                print("Poruku je stvarno potpisao ključ:", pgp_message["sender_id"])
            else:
                print("\nPotpis NIJE validan.")
                print("Poruka je možda promenjena ili potpis nije od tog pošiljaoca.")

        print("\nPrijem PGP poruke je završen.")
        """

    except Exception as e:
        print("Greška pri prijemu PGP poruke.")
        print("Detalj greške:", e)


"""
def receive_encrypted_message_file():
    file_path = MESSAGES_DIR / "enkriptovana_poruka.pgp"

    if not file_path.exists():
        print("Greška: enkriptovana .pgp poruka ne postoji.")
        return

    with open(file_path, "r", encoding="utf-8") as file:
        pgp_message = json.load(file)

    if not pgp_message["encrypted"]:
        print("Poruka nije enkriptovana.")
        return

    receiver = pgp_message["receiver"]

    receiver_private_key = find_key_by_name("private", receiver)

    if receiver_private_key is None:
        print("Greška: ne postoji privatni ključ primaoca.")
        return

    password = input("Unesi lozinku za Kristinin privatni ključ: ")

    try:
        if pgp_message["radix64"]:

            ciphertext = base64.b64decode(
                pgp_message["ciphertext"].encode("utf-8")
            )

            encrypted_session_key = base64.b64decode(
                pgp_message["encrypted_session_key"].encode("utf-8")
            )

            iv = base64.b64decode(
                pgp_message["iv"].encode("utf-8")
            )

        else:
            ciphertext = bytes.fromhex(pgp_message["ciphertext"])
            encrypted_session_key = bytes.fromhex(pgp_message["encrypted_session_key"])
            iv = bytes.fromhex(pgp_message["iv"])

        session_key = decrypt_session_key(
            encrypted_session_key=encrypted_session_key,
            private_key_path=receiver_private_key["path"],
            password=password
        )

        algorithm = pgp_message["algorithm"]

        if algorithm == "AES128":
            message = decrypt_message_aes128(
                ciphertext=ciphertext,
                session_key=session_key,
                iv=iv
            )

        elif algorithm == "TripleDES":
            message = decrypt_message_triple_des(
                ciphertext=ciphertext,
                session_key=session_key,
                iv=iv
            )

        else:
            print("Greška: nepoznat algoritam.")
            return

        print("\n=== DEKRIPTOVANA PGP PORUKA ===")
        print("Pošiljalac:", pgp_message["sender"])
        print("Primalac:", pgp_message["receiver"])
        print("Algoritam:", algorithm)

        print("\nOriginalna poruka:")
        print(message)

        print("\nDekripcija je uspešno izvršena.")

    except Exception as e:

        print("Greška: pogrešna lozinka ili neuspešna dekripcija.")

        print("Detalj greške:", e)

"""




