from openai import OpenAI
from config.settings import settings


class LLMService:

    def __init__(self):

        if settings.LLM_PROVIDER == "groq":

            self.client = OpenAI(
                api_key=settings.GROQ_API_KEY,
                base_url="https://api.groq.com/openai/v1"
            )

        elif settings.LLM_PROVIDER == "openai":

            self.client = OpenAI(
                api_key=settings.OPENAI_API_KEY
            )

        else:

            raise Exception("Unsupported LLM Provider")


llm_service = LLMService()