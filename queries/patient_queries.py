from database import run_query

def get_all_patients():
    query = """
        SELECT patient_id, name, blood_grp_needed,
               resource_needed, city, urgency, status
        FROM Patient
        ORDER BY
            CASE urgency
                WHEN 'critical' THEN 1
                WHEN 'moderate' THEN 2
                WHEN 'low'      THEN 3
            END
    """
    return run_query(query, fetch=True)


def get_patient_by_id(patient_id):
    query = "SELECT * FROM Patient WHERE patient_id = %s"
    return run_query(query, params=(patient_id,), fetch=True)


def get_critical_patients():
    query = """
        SELECT patient_id, name, blood_grp_needed,
               resource_needed, city, phone
        FROM Patient
        WHERE urgency = 'critical'
          AND status = 'searching'
        ORDER BY patient_id DESC
    """
    return run_query(query, fetch=True)


def insert_patient(name, blood_grp_needed, resource_needed,
                   hla_type_needed, city, phone, urgency):
    query = """
        INSERT INTO Patient
            (name, blood_grp_needed, resource_needed,
             hla_type_needed, city, phone, urgency, status)
        VALUES (%s, %s, %s, %s, %s, %s, %s, 'searching')
    """
    return run_query(query, params=(
        name, blood_grp_needed, resource_needed,
        hla_type_needed, city, phone, urgency
    ))


def update_patient_status(patient_id, status):
    query = """
        UPDATE Patient SET status = %s
        WHERE patient_id = %s
    """
    return run_query(query, params=(status, patient_id))


def delete_patient(patient_id):
    return run_query(
        "DELETE FROM Patient WHERE patient_id = %s",
        params=(patient_id,)
    )