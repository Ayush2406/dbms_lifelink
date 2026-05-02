# ─── queries/patient_queries.py ──────────────────────────────────────────────
# Raw SQL — no ORM

def get_all_patients(conn):
    cursor = conn.cursor(dictionary=True)
    cursor.execute("""
        SELECT patient_id, name, blood_grp_needed, resource_needed,
               hla_type_needed, city, phone, urgency, status
        FROM Patient
        ORDER BY FIELD(urgency, 'critical', 'moderate', 'low'), name
    """)
    rows = cursor.fetchall()
    cursor.close()
    return rows


def insert_patient(conn, name: str, blood_grp_needed: str, resource_needed: str,
                   hla_type_needed: str, city: str, phone: str, urgency: str):
    """
    Insert a new patient into the Patient table.
    Status defaults to 'searching' per schema.
    """
    cursor = conn.cursor()
    try:
        cursor.execute("""
            INSERT INTO Patient
                (name, blood_grp_needed, resource_needed, hla_type_needed,
                 city, phone, urgency, status)
            VALUES (%s, %s, %s, %s, %s, %s, %s, 'searching')
        """, (name, blood_grp_needed, resource_needed, hla_type_needed,
              city, phone, urgency))
        conn.commit()
        return cursor.lastrowid
    except Exception:
        conn.rollback()
        raise
    finally:
        cursor.close()