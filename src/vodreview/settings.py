"""Every setting in one place: read from environment variables, or from .env in the repo when running locally.
The names are the ones .env already uses (RIOT_API_KEY, LLM_MODEL, ...), in any case. Staging and production
will set the same names as real environment variables, so only the values differ between them."""
from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

ROOT = Path(__file__).resolve().parents[2]  # the repo: data/, frontend/ and .env live here when running locally


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=ROOT / ".env", extra="ignore")  # ignore .env lines not listed here

    data_dir: Path = ROOT / "data"  # reports, plus downloaded Riot and Data Dragon files
    frontend_dist: Path = ROOT / "frontend" / "dist"  # made by `npm run build`

    riot_api_key: str | None = None
    riot_id: str | None = None  # Name#TAG: whose game `analyze` reviews (until accounts know who you are)

    llm_provider: str = "anthropic"  # or "openai" for any OpenAI-compatible API (see coach/llm.py)
    llm_model: str | None = None
    llm_api_key: str | None = None
    llm_base_url: str | None = None
    anthropic_api_key: str | None = None


@lru_cache
def settings():
    """The settings, read once (restart the program after editing .env)."""
    return Settings()
