import psycopg2
from psycopg2.extras import RealDictCursor

def get_connection():
    conn = psycopg2.connect(
        host     = "localhost",
        database = "library_db",
        user     = "postgres",
        password = "yourpassword",   # change this
        port     = 5432
    )
    return conn