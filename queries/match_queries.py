from database import run_query

def get_all_matches():
    query = """
        SELECT m.match_id, p.name AS patient_name,
               d.name AS donor_name, m.resource_type, m.status
        FROM Match_Record m
        JOIN Patient p ON m.patient_id = p.patient_id
        JOIN Donor   d ON m.donor_id   = d.donor_id
        ORDER BY m.match_id DESC
    """
    return run_query(query, fetch=True)


def get_match_by_patient(patient_id):
    query = """
        SELECT m.match_id, d.name AS donor_name, d.phone,
               d.blood_group, m.resource_type, m.status
        FROM Match_Record m
        JOIN Donor d ON m.donor_id = d.donor_id
        WHERE m.patient_id = %s
    """
    return run_query(query, params=(patient_id,), fetch=True)


def insert_match(patient_id, donor_id, resource_type):
    query = """
        INSERT INTO Match_Record (patient_id, donor_id, resource_type, status)
        VALUES (%s, %s, %s, 'pending')
    """
    return run_query(query, params=(patient_id, donor_id, resource_type))


def update_match_status(match_id, status):
    query = """
        UPDATE Match_Record SET status = %s
        WHERE match_id = %s
    """
    return run_query(query, params=(status, match_id))


def get_patient_id_from_match(match_id):
    query = "SELECT patient_id FROM Match_Record WHERE match_id = %s"
    return run_query(query, params=(match_id,), fetch=True)