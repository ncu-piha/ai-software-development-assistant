from .llm_service import llm_service

model = llm_service.client

response = model.invoke("write the python code to print factorial")

print(response.content)