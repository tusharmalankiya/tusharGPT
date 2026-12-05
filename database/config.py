import psycopg2
import os
from dotenv import load_dotenv
load_dotenv()

# conn = psycopg2.connect(os.getenv("DB_LINK"))
# cur = conn.cursor()

def get_db_connection():
    return psycopg2.connect(os.getenv("DB_LINK"))