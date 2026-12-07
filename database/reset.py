from database.config import get_db_connection
import uuid
with get_db_connection() as conn:
    with conn.cursor() as cur:
        # cur.execute("TRUNCATE TABLE notes RESTART IDENTITY")
        cur.execute("DROP TABLE IF EXISTS notes CASCADE")
        cur.execute("DROP TABLE IF EXISTS conversations CASCADE")
        # conn.commit()

print('database resetted')