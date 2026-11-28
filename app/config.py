from pathlib import Path
from dotenv import load_dotenv
from pydantic_settings import BaseSettings, SettingsConfigDict


load_dotenv()  # puts provider keys into os.environ for LangChain


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")
    # jarvis_model: str = "anthropic:claude-sonnet-5-5"
    jarvis_model: str = "ollama:llama3.1:latest"
    jarvis_api_key: str = "59bb21b59f52b6981b9a3e0f86a1aee5554d9a06a6e49db83f5ba841f679a381"
    workspace: Path = Path("workspace")
    data_dir: Path = Path("data")
    max_output_chars: int = 6000  # cap every tool result
    recursion_limit: int = 25  # hard stop on runaway loops

    timezone: str = "Asia/Kolkata"
    allowed_origins: list[str] = ["http://localhost:5173"]


settings = Settings()
settings.workspace.mkdir(exist_ok=True)
settings.data_dir.mkdir(exist_ok=True)


# from pathlib import Path
# from pydantic_settings import BaseSettings, SettingsConfigDict


# class Settings(BaseSettings):
#     model_config = SettingsConfigDict(
#         env_file=".env",
#         extra="ignore"
#     )

#     # Local Ollama configuration
#     ollama_base_url: str = "http://localhost:11434"

#     # Default LLM for Jarvis (tool calling + reasoning)
#     jarvis_model: str = "ollama:qwen2.5-coder:7b"

#     # Embedding model for RAG / long-term memory
#     embedding_model: str = "ollama:nomic-embed-text:latest"

#     # Agent configuration
#     workspace: Path = Path("workspace")
#     data_dir: Path = Path("data")

#     # Output and execution limits
#     max_output_chars: int = 6000
#     recursion_limit: int = 25

#     # LLM generation settings
#     temperature: float = 0.2
#     num_ctx: int = 8192
#     num_predict: int = 2048


# settings = Settings()
