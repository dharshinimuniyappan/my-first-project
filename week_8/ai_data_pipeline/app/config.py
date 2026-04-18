from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"
INPUT_PATH = DATA_DIR / "input.json"
OUTPUT_PATH = DATA_DIR / "output.json"

DEFAULT_SCHEMA = [
    {
        "name": "id",
        "aliases": ["id", "record_id"],
        "required": True,
        "type": "int",
    },
    {
        "name": "customer_name",
        "aliases": ["customer_name", "name", "customer"],
        "required": True,
        "type": "str",
    },
    {
        "name": "email",
        "aliases": ["email", "email_address"],
        "required": True,
        "type": "str",
        "validator": "email",
    },
    {
        "name": "amount",
        "aliases": ["amount", "total", "payment"],
        "required": True,
        "type": "decimal",
        "minimum": 0,
    },
    {
        "name": "currency",
        "aliases": ["currency", "currency_code"],
        "required": False,
        "type": "str",
        "default": "USD",
    },
    {
        "name": "payment_method",
        "aliases": ["payment_method", "payment_type", "payment_mode"],
        "required": False,
        "type": "str",
        "default": "cash",
    },
    {
        "name": "balance",
        "aliases": ["balance", "remaining_balance"],
        "required": False,
        "type": "decimal",
        "default": 0,
    },
    {
        "name": "date",
        "aliases": ["date", "transaction_date", "created_at"],
        "required": True,
        "type": "date",
    },
]
