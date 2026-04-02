from dataclasses import dataclass
import os


@dataclass(frozen=True)
class Settings:
    app_title: str = "pastebin service"
    database_url: str = os.getenv(
        "DATABASE_URL",
        "postgresql+psycopg://postgres:postgres@localhost:5432/pastebin",
    )
    max_content_length: int = int(os.getenv("MAX_CONTENT_LENGTH", "10000"))
    max_title_length: int = 255
    max_language_length: int = 50
    max_expires_in_seconds: int = 31_536_000


settings = Settings()
