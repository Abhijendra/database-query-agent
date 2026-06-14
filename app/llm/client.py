import os
from langchain_openai import ChatOpenAI

def get_llm(model:str = None):
    provider = os.getenv("LLM_PROVIDER", "openai").lower()
    model = model or os.getenv("LLM_MODEL", "gpt-4o-mini")
    
    if provider == "openai":
        api_key = os.getenv("OPENAI_API_KEY")
        return ChatOpenAI(model=model, api_key=api_key)

    raise ValueError(f"Unsupported LLM_PROVIDER: {provider!r}. Add support in llm/client.py.")