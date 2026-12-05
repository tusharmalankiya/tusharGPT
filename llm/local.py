from openai import OpenAI
# from database.queries import retrive
from faiss_core.config import retrieve_context

# 1. Connect to Local Ollama
ollama_client = OpenAI(
    base_url="http://localhost:11434/v1",
    api_key="ollama"
)

with open("context/system_prompt.txt", 'r', encoding='utf-8') as file:
    system_prompt = file.read()

def model(query, context):
    return ollama_client.responses.create(
        model="huihui_ai/llama3.2-abliterate:3b",
        instructions=system_prompt + f"\nContext:{context}",
        input=query,
        stream=True
    )
    
# def rag(query):
#     result = retrive(query)

#     result_data = ""
#     for text, _ in result:
#         result_data += " " + text

#     response = model(query, result_data)
#     for event in response:
#         if event.type == 'response.output_text.delta':
#             yield event.delta


def faiss_rag(query):
    context_chunks = retrieve_context(query)
    
    context = context_chunks

    stream = model(query, context)
    for event in stream:
        if event.type == 'response.output_text.delta':
            yield event.delta