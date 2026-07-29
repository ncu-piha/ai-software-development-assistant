from langchain_groq import ChatGroq
from config.settings import settings


class LLMService:

    def __init__(self):

        if settings.LLM_PROVIDER == "groq":

            self.client = ChatGroq(
                api_key=settings.GROQ_API_KEY,
                model="llama-3.3-70b-versatile"
            )

        # elif settings.LLM_PROVIDER == "openai":

        #     self.client = OpenAI(
        #         api_key=settings.OPENAI_API_KEY
        #     )

        else:

            raise Exception("Unsupported LLM Provider")

    def get_client(self):
        return self.client

llm_service = LLMService()