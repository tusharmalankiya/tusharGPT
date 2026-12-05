from database.config import get_db_connection

with get_db_connection() as conn:
    with conn.cursor() as cur:
        # cur.execute("TRUNCATE TABLE notes RESTART IDENTITY")
        cur.execute("DROP TABLE IF EXISTS notes CASCADE")
        # conn.commit()

print('database resetted')