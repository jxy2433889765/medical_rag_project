# api/core/config.py
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    PROJECT_NAME: str = "Medical RAG API"
    VERSION: str = "1.0.0"
    
    CHROMA_DB_PATH: str = "./vector_db"
    OLLAMA_BASE_URL: str = "http://localhost:11434"
    EMBEDDING_MODEL: str = "jinaai/jina-embeddings-v2-small-en"
    LOG_LEVEL: str = "INFO"

    class Config:
        env_file = ".env"
        extra = "ignore"

# 实例化一个全局可用的配置对象
settings = Settings()