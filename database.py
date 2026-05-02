import mysql.connector
from mysql.connector import Error

DB_CONFIG = {
    "host": "localhost",
    "database": "lifelink",
    "user": "ayush",
    "password": "Ayush@123",
}

def get_connection():
    """
    Establish and return a MySQL connection.
    All SQL queries are executed via this connection — no ORM used.
    """
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        if conn.is_connected():
            return conn
    except Error as e:
        print(f"[DB ERROR] {e}")
    return None
