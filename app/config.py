from functools import lru_cache
import os
from pathlib import Path

from dotenv import load_dotenv
from pydantic import BaseModel


load_dotenv()


class Settings(BaseModel):
    data_dir: Path = Path("data")
    contracts_dir: Path = Path("data/contracts")
    knowledge_raw_dir: Path = Path("data/knowledge_raw")
    knowledge_index_dir: Path = Path("data/knowledge_index")
    reports_dir: Path = Path("data/reports")
    chunk_size: int = 2500
    chunk_overlap: int = 300
    retrieval_top_k: int = 5
    llm_provider: str = os.getenv("LLM_PROVIDER", "auto")
    llm_api_key: str | None = os.getenv("DASHSCOPE_API_KEY") or os.getenv("OPENAI_API_KEY")
    llm_base_url: str | None = os.getenv("LLM_BASE_URL")
    llm_model: str | None = os.getenv("LLM_MODEL")
    llm_temperature: float = float(os.getenv("LLM_TEMPERATURE", "0.6"))
    llm_top_p: float = float(os.getenv("LLM_TOP_P", "0.95"))
    llm_enable_thinking: bool = os.getenv("LLM_ENABLE_THINKING", "false").lower() == "true"
    embedding_api_key: str | None = os.getenv("EMBEDDING_API_KEY") or os.getenv("DASHSCOPE_API_KEY")
    embedding_base_url: str | None = os.getenv("EMBEDDING_BASE_URL") or os.getenv("LLM_BASE_URL")
    embedding_model: str | None = os.getenv("EMBEDDING_MODEL")

    def ensure_dirs(self) -> None:
        for path in (
            self.data_dir,
            self.contracts_dir,
            self.knowledge_raw_dir,
            self.knowledge_index_dir,
            self.reports_dir,
        ):
            path.mkdir(parents=True, exist_ok=True)


@lru_cache
def get_settings() -> Settings:
    settings = Settings()
    settings.ensure_dirs()
    return settings
