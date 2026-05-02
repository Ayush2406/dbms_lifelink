# ─── queries/inventory_queries.py ────────────────────────────────────────────
# Raw SQL — no ORM

def get_inventory(conn):
    """
    Return all inventory joined with center name and city.
    Only rows with at least 1 unit available.
    """
    cursor = conn.cursor(dictionary=True)
    cursor.execute("""
        SELECT ci.inventory_id, c.name AS center_name, c.city,
               c.phone AS center_phone, ci.resource_type,
               ci.blood_group, ci.units_available
        FROM Center_Inventory ci
        JOIN Donation_Center c ON ci.center_id = c.center_id
        WHERE ci.units_available > 0
        ORDER BY c.city, ci.resource_type
    """)
    rows = cursor.fetchall()
    cursor.close()
    return rows


def insert_inventory(conn, center_id: int, resource_type: str,
                     blood_group: str, units_available: int):
    cursor = conn.cursor()
    try:
        cursor.execute("""
            INSERT INTO Center_Inventory
                (center_id, resource_type, blood_group, units_available)
            VALUES (%s, %s, %s, %s)
        """, (center_id, resource_type, blood_group, units_available))
        conn.commit()
        return cursor.lastrowid
    except Exception:
        conn.rollback()
        raise
    finally:
        cursor.close()