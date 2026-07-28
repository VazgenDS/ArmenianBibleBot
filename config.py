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
            "Ստուգիր .env ֆայլը և համոզվիր, որ այն պահպանված է։"
        )

    return Config(
        bot_token=bot_token,
        database_path=BASE_DIR / "data" / "bible.db",
    )