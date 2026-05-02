# ─── queries/donor_queries.py ────────────────────────────────────────────────
# Raw SQL — no ORM

def get_all_donors(conn):
    """Return all donors with their resource types aggregated."""
    cursor = conn.cursor(dictionary=True)
    cursor.execute("""
        SELECT d.donor_id, d.name, d.blood_group, d.hla_type,
               d.city, d.phone, d.is_available, d.last_donation_date,
               GROUP_CONCAT(dr.resource_type ORDER BY dr.resource_type SEPARATOR ', ') AS resources
        FROM Donor d
        LEFT JOIN Donor_Resource_Types dr ON d.donor_id = dr.donor_id
        GROUP BY d.donor_id
        ORDER BY d.name
    """)
    rows = cursor.fetchall()
    cursor.close()
    return rows


def get_donor_by_id(conn, donor_id: int):
    cursor = conn.cursor(dictionary=True)
    cursor.execute("""
        SELECT d.donor_id, d.name, d.blood_group, d.hla_type,
               d.city, d.phone, d.is_available, d.last_donation_date,
               GROUP_CONCAT(dr.resource_type ORDER BY dr.resource_type SEPARATOR ', ') AS resources
        FROM Donor d
        LEFT JOIN Donor_Resource_Types dr ON d.donor_id = dr.donor_id
        WHERE d.donor_id = %s
        GROUP BY d.donor_id
    """, (donor_id,))
    row = cursor.fetchone()
    cursor.close()
    return row


def insert_donor(conn, name: str, blood_group: str, hla_type: str,
                 city: str, phone: str, resource_types: list):
    """
    Insert a new donor and their resource types.
    Uses two separate INSERT statements — no ORM.
    """
    cursor = conn.cursor()
    try:
        cursor.execute("""
            INSERT INTO Donor (name, blood_group, hla_type, city, phone, is_available)
            VALUES (%s, %s, %s, %s, %s, TRUE)
        """, (name, blood_group, hla_type, city, phone))
        donor_id = cursor.lastrowid

        for rtype in resource_types:
            cursor.execute("""
                INSERT INTO Donor_Resource_Types (donor_id, resource_type)
                VALUES (%s, %s)
            """, (donor_id, rtype))

        conn.commit()
        return donor_id
    except Exception:
        conn.rollback()
        raise
    finally:
        cursor.close()