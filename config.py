import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv


BASE_DIR = Path(__file__).resolve().parent
ENV_FILE = BASE_DIR / ".env"

load_dotenv(ENV_FILE)


@dataclass(frozen=True)
class Config:
    bot_token: str
    database_path: Path


def load_config() -> Config:
    bot_token = os.getenv("BOT_TOKEN")

    if not bot_token:
        raise ValueError(
            "BOT_TOKEN-ը չի գտնվել։ "
            "Ստուգեք .env ֆայլը և համոզվեք, որ այն պահպանված է։"
        )

    database_path_value = os.getenv(
        "DATABASE_PATH",
        "data/bible.db",
    )

    database_path = Path(database_path_value)

    if not database_path.is_absolute():
        database_path = BASE_DIR / database_path

    return Config(
        bot_token=bot_token,
        database_path=database_path,
    )
