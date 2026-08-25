from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
DB_PATH = DATA_DIR / "evoting.db"
KEY_PATH = DATA_DIR / "paillier_keys.json"

APP_TITLE = "E-Voting • Privacy Preserving"
APP_VERSION = "2.0"
