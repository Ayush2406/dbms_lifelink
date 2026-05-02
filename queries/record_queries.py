# ─── queries/record_queries.py ───────────────────────────────────────────────
# Raw SQL — no ORM

def get_all_records(conn):
    cursor = conn.cursor(dictionary=True)
    cursor.execute("""
        SELECT dr.record_id, d.name AS donor_name, c.name AS center_name,
               c.city, dr.resource_type, dr.donation_date
        FROM Donation_Record dr
        JOIN Donor d           ON dr.donor_id  = d.donor_id
        JOIN Donation_Center c ON dr.center_id = c.center_id
        ORDER BY dr.donation_date DESC
    """)
    rows = cursor.fetchall()
    cursor.close()
    return rows


def insert_record(conn, donor_id: int, center_id: int,
                  resource_type: str, donation_date: str):
    """
    Insert a donation record.
    The TRIGGER after_donation_record_insert will auto-update
    Donor.last_donation_date.
    """
    cursor = conn.cursor()
    try:
        cursor.execute("""
            INSERT INTO Donation_Record
                (donor_id, center_id, resource_type, donation_date)
            VALUES (%s, %s, %s, %s)
        """, (donor_id, center_id, resource_type, donation_date))
        conn.commit()
        return cursor.lastrowid
    except Exception:
        conn.rollback()
        raise
    finally:
        cursor.close()