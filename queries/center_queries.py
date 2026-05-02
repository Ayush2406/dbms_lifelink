def get_all_centers(conn):
    cursor = conn.cursor(dictionary=True)
    query = """
    SELECT center_id, name, city, phone, type
    FROM Donation_Center
    """
    cursor.execute(query)
    results = cursor.fetchall()
    cursor.close()
    return results