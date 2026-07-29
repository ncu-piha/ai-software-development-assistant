from services.llm_service import llm_service
from langchain_core.prompts import PromptTemplate

llm = llm_service.client

# response = llm.invoke("write the python code only to print factorial")
prompt = PromptTemplate.from_template("{input}")
user_input = input("Enter your prompt: ")
res = prompt.invoke({"input": user_input})
response = llm.invoke(res)
print(response.content)