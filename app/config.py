import os
from dotenv import load_dotenv

load_dotenv(override=True)

class Config:
    provider = os.getenv("LLM_PROVIDER", "openai").lower()
    model = os.getenv("LLM_MODEL", "gpt-4o-mini")