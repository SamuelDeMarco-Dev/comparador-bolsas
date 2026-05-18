from pathlib import Path

BASE_DIR = Path(__file__).parent.parent
DATA_DIR = BASE_DIR / "data"
UPLOADS_DIR = DATA_DIR / "uploads"
PROCESSED_DIR = DATA_DIR / "processed"
DATABASE_DIR = DATA_DIR / "database"
DATABASE_PATH = DATABASE_DIR / "comparador.db"
EXAMPLES_DIR = DATA_DIR / "examples"

for _dir in [UPLOADS_DIR, PROCESSED_DIR, DATABASE_DIR, EXAMPLES_DIR]:
    _dir.mkdir(parents=True, exist_ok=True)

LIMIAR_RENDA_PERCENTUAL = 10.0
LIMIAR_RENDA_ABSOLUTO = 100.0
