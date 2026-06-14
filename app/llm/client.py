import os
from langchain_openai import ChatOpenAI
from app.config import Config

def get_llm(model:str = None):
    provider = Config.provider
    model = model or Config.model
    
    if provider == "openai":
        api_key = os.getenv("OPENAI_API_KEY")
        return ChatOpenAI(model=model, api_key=api_key)

    raise ValueError(f"Unsupported LLM_PROVIDER: {provider!r}. Add support in llm/client.py.")