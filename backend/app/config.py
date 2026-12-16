from pydantic_settings import BaseSettings, SettingsConfigDict
class Settings(BaseSettings):
    database_url: str = "sqlite:///./ragforge.db"
    chunk_size: int = 900
    chunk_overlap: int = 120
    retrieval_top_k: int = 8
    rerank_top_k: int = 5
    min_relevance_score: float = 0.015
    llm_provider: str = "extractive"
    openai_api_key: str = ""
    openai_model: str = "gpt-4o-mini"
    ollama_base_url: str = "http://localhost:11434"
    ollama_model: str = "llama3.1"
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")
settings = Settings()
