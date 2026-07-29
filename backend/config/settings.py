from dotenv import load_dotenv
import os

load_dotenv()


class Settings:

    LLM_PROVIDER = os.getenv("LLM_PROVIDER", "groq")

    GROQ_API_KEY = os.getenv("GROQ_API_KEY")

    # OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

    MAX_RETRIES = 3


settings = Settings()