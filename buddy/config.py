"""Settings from the environment (and .env). Names are listed in .env.example."""
import os
from dataclasses import dataclass, field

from dotenv import load_dotenv


@dataclass(frozen=True)
class Settings:
    gemini_api_key: str = field(repr=False)
    chat_model: str = "gemini-3.5-flash-lite"
    embed_model: str = "gemini-embedding-001"
    threshold: float = 0.35


def load_settings(env=None) -> Settings:
    """Read settings. With no argument, load .env and use os.environ."""
    if env is None:
        load_dotenv()
        env = os.environ
    return Settings(
        gemini_api_key=env.get("GEMINI_API_KEY", ""),
        chat_model=env.get("GEMINI_CHAT_MODEL") or Settings.chat_model,
        embed_model=env.get("GEMINI_EMBED_MODEL") or Settings.embed_model,
        threshold=float(env.get("SIMILARITY_THRESHOLD") or Settings.threshold),
    )
