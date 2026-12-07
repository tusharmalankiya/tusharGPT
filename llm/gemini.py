import os
from google import genai
from database.queries import retrive
# from faiss_core.config import retrieve_context
import streamlit as st

MODEL_NAME='gemini-3.5-flash-lite'

with open("context/system_prompt.txt", "r", encoding="utf-8") as file:
    system_prompt = file.read()

# client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
client = genai.Client(api_key=st.secrets['GEMINI_API_KEY']);


def model(query, context):
    return client.interactions.create(
        system_instruction=system_prompt + f"\nContent: {context}",
        model=MODEL_NAME,
        input=query,
        stream=True,
        generation_config={
            'temperature': 0.5,
            'max_output_tokens': 4097,
            'thinking_level': 'medium',
        }
    )


def rag(query):
    result = retrive(query)

    result_data = ""
    for text, _ in result:
        result_data += ' ' + text

    # print(result_data)
    stream = model(query, result_data)

    for event in stream:
        if event.event_type == "step.delta" and event.delta.type == "text":
            yield event.delta.text


def refine_query(query, chat_history):
    response = client.interactions.create(
            system_instruction=f"Refine the user's query using relevant context from the chat history only if the context is missing. Resolve ambiguous references and add missing context while preserving the original intent. Make the query standalone and optimized for semantic search. Do not answer the query or invent information.Output ONLY the refined query, with no additional text. \nchat_history: {chat_history}",
            model=MODEL_NAME,
            input=query,
        generation_config={
            'temperature': 0.5,
            'max_output_tokens': 4097,
            'thinking_level': 'medium',
        }
            # stream=True,
        )
    return response.output_text

    # for event in stream:
    #         if event.event_type == "step.delta" and event.delta.type == "text":
    #             yield event.delta.text

# def faiss_rag(query):
#     context_chunks = retrieve_context(query)
    
#     context = context_chunks

#     stream = model(query, context)
#     for event in stream:
#             if event.event_type == "step.delta" and event.delta.type == "text":
#                 yield event.delta.text
