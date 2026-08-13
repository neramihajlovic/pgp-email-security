import shutil

from rsa_keys import *


def get_key_size_from_pem(path, password=None):
    try:
        with open(path, "rb") as file:
            data = file.read()

        try:
            key = serialization.load_pem_public_key(data)
            return key.key_size
        except Exception:
            pass

        try:
            key = serialization.load_pem_private_key(data, password=None)
            return key.key_size
        except Exception:
            pass

        if password:
            try:
                key = serialization.load_pem_private_key(
                    data,
                    password=password.encode("utf-8")
                )
                return key.key_size
            except Exception:
                pass

    except Exception:
        pass

    return "?"


def get_public_key_from_pem(path):
    with open(path, "rb") as file:
        data = file.read()

    return serialization.load_pem_public_key(data)


def get_private_key_from_pem(path, password):
    with open(path, "rb") as file:
        data = file.read()

    return serialization.load_pem_private_key(
        data,
        password=password.encode("utf-8")
    )


def get_key_id_from_pem(path, password=None):
    try:
        with open(path, "rb") as file:
            data = file.read()

        public_key = None

        try:
            public_key = serialization.load_pem_public_key(data)
        except Exception:
            try:
                private_key = serialization.load_pem_private_key(data, password=None)
                public_key = private_key.public_key()
            except Exception:
                if password:
                    try:
                        private_key = serialization.load_pem_private_key(
                            data,
                            password=password.encode("utf-8")
                        )
                        public_key = private_key.public_key()
                    except Exception:
                        pass

        if public_key:
            return make_key_id_from_pubkey(public_key)

    except Exception:
        pass

    return "?"


def export_keys_to_folder(name, export_type, destination_folder):
    name = name.strip().lower()
    destination_folder = Path(destination_folder)

    keyring = load_keyring()
    exported_files = []

    if export_type in ("public", "pair"):
        for key in keyring["public_keys"]:
            if key["name"].lower() == name:
                source_path = Path(key["path"])

                if source_path.exists():
                    shutil.copy(source_path, destination_folder / source_path.name)
                    exported_files.append(source_path.name)

    if export_type == "pair":
        for key in keyring["private_keys"]:
            if key["name"].lower() == name:
                source_path = Path(key["path"])

                if source_path.exists():
                    shutil.copy(source_path, destination_folder / source_path.name)
                    exported_files.append(source_path.name)

    return exported_files


def import_key_pair(public_source_path, private_source_path, name, email, password):

    public_source_path = Path(public_source_path)
    private_source_path = Path(private_source_path)
    name = name.strip()
    email = email.strip()

    if not name or not email:
        raise ValueError("Ime i email su obavezni.")

    if password is None or password == "":
        raise ValueError("Lozinka privatnog ključa je obavezna.")

    with open(public_source_path, "rb") as file:
        public_raw = file.read()

    with open(private_source_path, "rb") as file:
        private_raw = file.read()

    if b"PUBLIC KEY" not in public_raw or b"PRIVATE KEY" in public_raw:
        raise ValueError("Prvi fajl mora biti javni .pem ključ.")

    if b"PRIVATE KEY" not in private_raw or b"PUBLIC KEY" in private_raw:
        raise ValueError("Drugi fajl mora biti privatni .pem ključ.")

    try:
        public_key = get_public_key_from_pem(public_source_path)
    except Exception:
        raise ValueError("Javni ključ nije validan.")

    try:
        private_key = get_private_key_from_pem(private_source_path, password)
    except Exception:
        raise ValueError("Pogrešna lozinka ili neispravan privatni ključ.")

    public_key_id = make_key_id_from_pubkey(public_key)
    private_key_id = make_key_id_from_pubkey(private_key.public_key())

    if public_key_id != private_key_id:
        raise ValueError(
            "Javni i privatni ključ nisu isti par.\n"
            f"Javni key_id: {public_key_id}\n"
            f"Privatni key_id: {private_key_id}"
        )

    key_id = public_key_id
    key_size = public_key.key_size

    keyring = load_keyring()

    for key in keyring.get("public_keys", []):
        if key.get("key_id", "").lower() == key_id.lower():
            raise ValueError(f"Javni ključ sa key_id '{key_id}' već postoji.")

    for key in keyring.get("private_keys", []):
        if key.get("key_id", "").lower() == key_id.lower():
            raise ValueError(f"Privatni ključ sa key_id '{key_id}' već postoji.")

    public_destination_path = PUBLIC_KEYS_DIR / f"{key_id}_public.pem"
    private_destination_path = PRIVATE_KEYS_DIR / f"{key_id}_private.pem"

    if public_destination_path.exists() or private_destination_path.exists():
        raise ValueError("Fajlovi za ovaj key_id već postoje u folderima ključeva.")

    shutil.copy(public_source_path, public_destination_path)
    shutil.copy(private_source_path, private_destination_path)

    created = current_time()

    public_key_info = {
        "name": name,
        "email": email,
        "key_id": key_id,
        "type": "public",
        "key_size": key_size,
        "path": str(public_destination_path),
        "created_at": created
    }

    private_key_info = {
        "name": name,
        "email": email,
        "key_id": key_id,
        "type": "private",
        "key_size": key_size,
        "path": str(private_destination_path),
        "created_at": created
    }

    keyring["public_keys"].append(public_key_info)
    keyring["private_keys"].append(private_key_info)

    save_keyring(keyring)

    return {
        "public": public_key_info,
        "private": private_key_info,
        "key_id": key_id
    }



def import_public_key(source_path, name, email):
    source_path = Path(source_path)
    name = name.strip()
    email = email.strip()

    if not name or not email:
        raise ValueError("Ime i email su obavezni.")

    with open(source_path, "rb") as file:
        public_raw = file.read()

    if b"PUBLIC KEY" not in public_raw or b"PRIVATE KEY" in public_raw:
        raise ValueError("Odabrani fajl mora biti javni .pem ključ.")

    try:
        public_key = get_public_key_from_pem(source_path)
    except Exception:
        raise ValueError("Javni ključ nije validan.")

    key_id = make_key_id_from_pubkey(public_key)
    key_size = public_key.key_size

    keyring = load_keyring()

    for key in keyring.get("public_keys", []):
        if key.get("key_id", "").lower() == key_id.lower():
            raise ValueError(f"Javni ključ sa key_id '{key_id}' već postoji u prstenu.")

    public_destination_path = PUBLIC_KEYS_DIR / f"{key_id}_public.pem"

    if public_destination_path.exists():
        raise ValueError("Fajl za ovaj key_id već postoji u folderu javnih ključeva.")

    shutil.copy(source_path, public_destination_path)

    public_key_info = {
        "name": name,
        "email": email,
        "key_id": key_id,
        "type": "public",
        "key_size": key_size,
        "path": str(public_destination_path),
        "created_at": current_time()
    }

    keyring["public_keys"].append(public_key_info)
    save_keyring(keyring)

    return {
        "public": public_key_info,
        "key_id": key_id
    }


def import_private_key(source_path, name, email, password):
    raise ValueError("Uvoz samo privatnog ključa je isključen. Uvezite ceo par ključeva.")