# ─── queries/center_queries.py ───────────────────────────────────────────────
# Raw SQL — no ORM

def get_all_centers(conn):
    cursor = conn.cursor(dictionary=True)
    cursor.execute("""
        SELECT center_id, name, city, phone, type
        FROM Donation_Center
        ORDER BY name
    """)
    rows = cursor.fetchall()
    cursor.close()
    return rows


def insert_center(conn, name: str, city: str, phone: str, center_type: str):
    cursor = conn.cursor()
    try:
        cursor.execute("""
            INSERT INTO Donation_Center (name, city, phone, type)
            VALUES (%s, %s, %s, %s)
        """, (name, city, phone, center_type))
        conn.commit()
        return cursor.lastrowid
    except Exception:
        conn.rollback()
        raise
    finally:
        cursor.close()