import os
from google import genai
from database.queries import retrive
# from faiss_core.config import retrieve_context
import streamlit as st

with open("context/system_prompt.txt", "r", encoding="utf-8") as file:
    system_prompt = file.read()

# client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
client = genai.Client(api_key=st.secrets['GEMINI_API_KEY']);


def model(query, context):
    return client.interactions.create(
        system_instruction=system_prompt + f"\nContent: {context}",
        model="gemini-3.1-flash-lite",
        input=query,
        stream=True,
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


# def faiss_rag(query):
#     context_chunks = retrieve_context(query)
    
#     context = context_chunks

#     stream = model(query, context)
#     for event in stream:
#             if event.event_type == "step.delta" and event.delta.type == "text":
#                 yield event.delta.text
