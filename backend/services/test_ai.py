from services.llm_service import llm_service

llm = llm_service.client

response = llm.invoke("write the python code to print factorial")

print(response.content)