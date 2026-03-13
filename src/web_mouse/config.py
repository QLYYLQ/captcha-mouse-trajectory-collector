from dataclasses import dataclass, field
from pathlib import Path


@dataclass(frozen=True)
class Settings:
    host: str = "0.0.0.0"
    port: int = 8000
    db_path: Path = field(default_factory=lambda: Path(__file__).resolve().parents[2] / "data" / "web_mouse.db")
    templates_dir: Path = field(default_factory=lambda: Path(__file__).resolve().parents[2] / "templates")
    static_dir: Path = field(default_factory=lambda: Path(__file__).resolve().parents[2] / "static")


settings = Settings()
