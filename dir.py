from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent

PUBLIC_KEYS_DIR = BASE_DIR / "public_keys"
PRIVATE_KEYS_DIR = BASE_DIR / "private_keys"
MESSAGES_DIR = BASE_DIR / "messages"

KEYRING_FILE = BASE_DIR / "keyring.json"