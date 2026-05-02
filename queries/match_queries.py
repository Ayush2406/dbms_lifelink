# ─── queries/match_queries.py ────────────────────────────────────────────────
# Raw SQL — no ORM
#
# Matching rules (VERY IMPORTANT):
#   blood / platelets  → same blood group required
#   plasma             → blood group ignored
#   bone_marrow        → HLA type must match
#
# All cases also require: same city, donor is_available = TRUE

def find_matches(conn, city: str, resource_type: str,
                 blood_group: str = None, hla_type: str = None):
    cursor = conn.cursor(dictionary=True)

    sql = """
        SELECT d.donor_id, d.name, d.blood_group, d.hla_type, d.city, d.phone
        FROM Donor d
        JOIN Donor_Resource_Types dr ON d.donor_id = dr.donor_id
        WHERE d.is_available = TRUE
          AND LOWER(d.city) = LOWER(%s)
          AND dr.resource_type = %s
    """
    params = [city, resource_type]

    if resource_type == "bone_marrow":
        sql += " AND d.hla_type = %s"
        params.append(hla_type)
    elif resource_type in ("blood", "platelets"):
        sql += " AND d.blood_group = %s"
        params.append(blood_group)
    # plasma: no extra filter

    cursor.execute(sql, tuple(params))
    rows = cursor.fetchall()
    cursor.close()
    return rows


def get_all_matches(conn):
    cursor = conn.cursor(dictionary=True)
    cursor.execute("""
        SELECT mr.match_id, mr.patient_id, p.name AS patient_name,
               mr.donor_id, d.name AS donor_name,
               mr.resource_type, mr.status
        FROM Match_Record mr
        JOIN Patient p ON mr.patient_id = p.patient_id
        JOIN Donor d   ON mr.donor_id   = d.donor_id
        ORDER BY mr.match_id DESC
    """)
    rows = cursor.fetchall()
    cursor.close()
    return rows


def insert_match_record(conn, patient_id: int, donor_id: int, resource_type: str):
    """
    Insert into Match_Record.
    The TRIGGER after_match_record_insert will automatically update
    Patient.status → 'fulfilled'.
    """
    cursor = conn.cursor()
    try:
        cursor.execute("""
            INSERT INTO Match_Record (patient_id, donor_id, resource_type, status)
            VALUES (%s, %s, %s, 'confirmed')
        """, (patient_id, donor_id, resource_type))

        # Mark donor unavailable so they won't appear in future searches
        cursor.execute("""
            UPDATE Donor SET is_available = FALSE WHERE donor_id = %s
        """, (donor_id,))

        conn.commit()
        return cursor.lastrowid
    except Exception:
        conn.rollback()
        raise
    finally:
        cursor.close()