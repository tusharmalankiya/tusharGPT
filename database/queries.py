import psycopg2

from embedding.config import model
from database.config import get_db_connection

class VectorSearchError(Exception):
    pass

def retrive(query):
    query_vector = model(query).embeddings[0].values
    try:
        with get_db_connection() as conn:
            with conn.cursor() as cur:    
                cur.execute("SELECT content, 1 - (embedding <=> %s::vector) AS similarity FROM notes WHERE 1 - (embedding <=> %s::vector) > 0.4 ORDER BY embedding <=> %s::vector LIMIT 3", (str(query_vector), str(query_vector), str(query_vector) ))
                return cur.fetchall()
    except psycopg2.OperationalError as e:
        print(e)
        raise VectorSearchError("Vector search error") from e
