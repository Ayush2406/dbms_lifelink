from database import run_query

def get_all_records():
    query = """
        SELECT dr.record_id, d.name AS donor_name,
               dc.name AS center_name, dr.resource_type,
               dr.donation_date
        FROM Donation_Record dr
        JOIN Donor           d  ON dr.donor_id  = d.donor_id
        JOIN Donation_Center dc ON dr.center_id = dc.center_id
        ORDER BY dr.donation_date DESC
    """
    return run_query(query, fetch=True)


def get_records_by_donor(donor_id):
    query = """
        SELECT dr.record_id, dc.name AS center_name,
               dr.resource_type, dr.donation_date
        FROM Donation_Record dr
        JOIN Donation_Center dc ON dr.center_id = dc.center_id
        WHERE dr.donor_id = %s
        ORDER BY dr.donation_date DESC
    """
    return run_query(query, params=(donor_id,), fetch=True)


def insert_record(donor_id, center_id, resource_type, donation_date):
    query = """
        INSERT INTO Donation_Record
            (donor_id, center_id, resource_type, donation_date)
        VALUES (%s, %s, %s, %s)
    """
    return run_query(query, params=(donor_id, center_id, resource_type, donation_date))


def get_monthly_stats():
    query = """
        SELECT resource_type, COUNT(*) AS total_donations
        FROM Donation_Record
        WHERE MONTH(donation_date) = MONTH(CURDATE())
          AND YEAR(donation_date)  = YEAR(CURDATE())
        GROUP BY resource_type
        ORDER BY total_donations DESC
    """
    return run_query(query, fetch=True)