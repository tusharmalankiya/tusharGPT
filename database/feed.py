from dotenv import load_dotenv

load_dotenv()

from google.genai import types
from embedding.config import model
from database.config import get_db_connection

with open("data/data.txt", "r", encoding="utf-8") as file:
    text_list = [line.strip() for line in file if line.strip()]

content_list = [
    types.Content(parts=[types.Part.from_text(text=line)]) for line in text_list
]

result = model(content_list)
vectors = result.embeddings

# with open('data.txt', 'r', encoding='utf-8') as text_list:
with get_db_connection() as conn:
    with conn.cursor() as cur:
        cur.execute("CREATE EXTENSION IF NOT EXISTS vector")
        cur.execute("CREATE TABLE IF NOT EXISTS notes (id BIGSERIAL PRIMARY KEY,content TEXT NOT NULL,embedding vector(768))")
        cur.execute("CREATE TABLE IF NOT EXISTS conversations (id BIGSERIAL PRIMARY KEY, conversion_id TEXT NOT NULL, user_query TEXT NOT NULL, bot_reply TEXT NOT NULL, created_at TIMESTAMPTZ NOT NULL DEFAULT NOW())")
        print('table created')
        for line_num, line in enumerate(text_list):
            if not line:
                continue
            cur.execute(
                "INSERT INTO notes (content, embedding) VALUES (%s, %s)",
                (line.strip(), str(vectors[line_num].values)),
            )
print("context feeding done")
