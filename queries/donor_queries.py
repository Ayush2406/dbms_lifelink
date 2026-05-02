def create_donor(conn, name: str, blood_group: str, city: str, phone: str):
    cursor = conn.cursor()
    query = """
    INSERT INTO Donor (name, blood_group, city, phone)
    VALUES (%s, %s, %s, %s)
    """
    try:
        cursor.execute(query, (name, blood_group, city, phone))
        conn.commit()
        return cursor.lastrowid
    except Exception as e:
        conn.rollback()
        raise e
    finally:
        cursor.close()


def search_donors(conn, blood_group: str, city: str = None):
    cursor = conn.cursor(dictionary=True)
    
    if city:
        query = """
        SELECT donor_id, name, blood_group, city, phone
        FROM Donor
        WHERE blood_group = %s AND city LIKE %s AND is_available = 1
        """
        cursor.execute(query, (blood_group, f"%{city}%"))
    else:
        query = """
        SELECT donor_id, name, blood_group, city, phone
        FROM Donor
        WHERE blood_group = %s AND is_available = 1
        """
        cursor.execute(query, (blood_group,))
        
    results = cursor.fetchall()
    cursor.close()
    return results