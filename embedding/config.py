import os
from google import genai
from google.genai import types
import streamlit as st

# from dotenv import load_dotenv
# load_dotenv()

# client = genai.Client(api_key=os.getenv('GEMINI_API_KEY'));
client = genai.Client(api_key=st.secrets['GEMINI_API_KEY']);

def model(query):
    return client.models.embed_content(
        model="gemini-embedding-2",
        contents=query,
        config=types.EmbedContentConfig(
            task_type="RETRIEVAL_DOCUMENT",
            output_dimensionality=768
            )
)

def query_model(query):
    return client.models.embed_content(
    model="gemini-embedding-2",
    contents=query,
    config=types.EmbedContentConfig(
        task_type="RETRIEVAL_QUERY",
        output_dimensionality=768, 
    ),
)