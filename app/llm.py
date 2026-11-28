from langchain.chat_models import init_chat_model
from .config import settings


def get_model(**kwargs):
    # No temperature by default: some newer reasoning models reject custom values.
    return init_chat_model(settings.jarvis_model, **kwargs)


def get_embeddings():
    from langchain_ollama import OllamaEmbeddings
    # free, local
    return OllamaEmbeddings(model="nomic-embed-text:latest")
