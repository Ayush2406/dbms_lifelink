from database import run_query

def get_all_inventory():
    query = """
        SELECT ci.inventory_id, dc.name AS center_name,
               dc.city, ci.resource_type,
               ci.blood_group, ci.units_available
        FROM Center_Inventory ci
        JOIN Donation_Center dc ON ci.center_id = dc.center_id
        ORDER BY dc.city, ci.resource_type
    """
    return run_query(query, fetch=True)


def get_low_stock(threshold=5):
    query = """
        SELECT dc.name AS center_name, dc.city, dc.phone,
               ci.resource_type, ci.blood_group, ci.units_available
        FROM Center_Inventory ci
        JOIN Donation_Center dc ON ci.center_id = dc.center_id
        WHERE ci.units_available <= %s
        ORDER BY ci.units_available ASC
    """
    return run_query(query, params=(threshold,), fetch=True)


def insert_inventory(center_id, resource_type, blood_group, units):
    query = """
        INSERT INTO Center_Inventory
            (center_id, resource_type, blood_group, units_available)
        VALUES (%s, %s, %s, %s)
    """
    return run_query(query, params=(center_id, resource_type, blood_group, units))


def update_inventory_units(inventory_id, units):
    query = """
        UPDATE Center_Inventory
        SET units_available = %s
        WHERE inventory_id = %s
    """
    return run_query(query, params=(units, inventory_id))


def decrement_inventory(center_id, resource_type):
    query = """
        UPDATE Center_Inventory
        SET units_available = units_available - 1
        WHERE center_id = %s
          AND resource_type = %s
          AND units_available > 0
    """
    return run_query(query, params=(center_id, resource_type))