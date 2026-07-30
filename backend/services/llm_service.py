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


    def generate(self, prompt: str) -> str:
        response = self.client.invoke(prompt)
        return response.content

llm_service = LLMService()