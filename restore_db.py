import mysql.connector

def restore_database():
    conn = mysql.connector.connect(
        host="localhost",
        user="ayush",
        password="Ayush@123"
    )
    cursor = conn.cursor()
    
    try:
        # Drop and create
        cursor.execute("DROP DATABASE IF EXISTS lifelink")
        cursor.execute("CREATE DATABASE lifelink")
        cursor.execute("USE lifelink")
        
        # 1. Execute original schema
        print("Executing original schema...")
        with open('/home/ayush/Desktop/dbms_project/dbms_lifelink/DBMS-Project-LifeLink/LifeLink/schema.sql', 'r') as f:
            schema_sql = f.read()
        for statement in schema_sql.split(';'):
            if statement.strip():
                cursor.execute(statement)
                
        # 2. Execute original donors inserts
        print("Executing donors.sql...")
        with open('/home/ayush/Desktop/dbms_project/donors.sql', 'r') as f:
            donors_sql = f.read()
        for statement in donors_sql.split(';'):
            if statement.strip():
                cursor.execute(statement)
                
        conn.commit()
        
        # 3. Insert mappings for Donor_Resource_Types
        print("Mapping resources to donors...")
        # Give first 25 donors blood, next 25 bone marrow
        for i in range(1, 26):
            cursor.execute("INSERT INTO Donor_Resource_Types (donor_id, resource_type) VALUES (%s, 'blood')", (i,))
        for i in range(26, 51):
            cursor.execute("INSERT INTO Donor_Resource_Types (donor_id, resource_type) VALUES (%s, 'bone_marrow')", (i,))
            
        # 4. Insert Centers and Inventory
        print("Inserting Centers & Inventory...")
        cursor.execute("INSERT INTO Donation_Center (name, city, phone, type) VALUES ('City Hospital', 'Delhi', '1234', 'hospital')")
        cursor.execute("INSERT INTO Donation_Center (name, city, phone, type) VALUES ('LifeBlood Center', 'Mumbai', '5678', 'blood_bank')")
        cursor.execute("INSERT INTO Center_Inventory (center_id, resource_type, blood_group, units_available) VALUES (1, 'blood', 'A+', 20)")
        cursor.execute("INSERT INTO Center_Inventory (center_id, resource_type, blood_group, units_available) VALUES (2, 'plasma', 'B+', 15)")
        
        # 5. Apply Triggers & Cursors
        print("Applying Triggers & Cursors...")
        trigger1 = """
        CREATE TRIGGER after_donation_record_insert
        AFTER INSERT ON Donation_Record
        FOR EACH ROW
        BEGIN
            UPDATE Donor 
            SET last_donation_date = NEW.donation_date 
            WHERE donor_id = NEW.donor_id;
        END;
        """
        cursor.execute(trigger1)
        
        trigger2 = """
        CREATE TRIGGER after_match_record_insert
        AFTER INSERT ON Match_Record
        FOR EACH ROW
        BEGIN
            UPDATE Patient 
            SET status = 'fulfilled' 
            WHERE patient_id = NEW.patient_id;
        END;
        """
        cursor.execute(trigger2)
        
        cursor_proc = """
        CREATE PROCEDURE AssignBestDonors()
        BEGIN
            DECLARE done INT DEFAULT FALSE;
            DECLARE p_id INT;
            DECLARE p_city VARCHAR(100);
            DECLARE p_blood VARCHAR(5);
            DECLARE p_hla VARCHAR(50);
            DECLARE p_resource VARCHAR(50);
            
            DECLARE d_id INT;
            
            DECLARE patient_cursor CURSOR FOR 
                SELECT patient_id, city, blood_grp_needed, hla_type_needed, resource_needed 
                FROM Patient 
                WHERE status = 'searching' 
                ORDER BY CASE urgency WHEN 'critical' THEN 3 WHEN 'moderate' THEN 2 ELSE 1 END DESC;
                
            DECLARE CONTINUE HANDLER FOR NOT FOUND SET done = TRUE;
            
            OPEN patient_cursor;
            
            read_loop: LOOP
                FETCH patient_cursor INTO p_id, p_city, p_blood, p_hla, p_resource;
                IF done THEN
                    LEAVE read_loop;
                END IF;
                
                SET d_id = NULL;
                
                IF p_resource = 'bone_marrow' THEN
                    SELECT d.donor_id INTO d_id
                    FROM Donor d
                    JOIN Donor_Resource_Types dr ON d.donor_id = dr.donor_id
                    WHERE d.is_available = TRUE 
                      AND d.city = p_city 
                      AND dr.resource_type = p_resource
                      AND d.hla_type = p_hla
                    LIMIT 1;
                ELSEIF p_resource = 'plasma' THEN
                    SELECT d.donor_id INTO d_id
                    FROM Donor d
                    JOIN Donor_Resource_Types dr ON d.donor_id = dr.donor_id
                    WHERE d.is_available = TRUE 
                      AND d.city = p_city 
                      AND dr.resource_type = p_resource
                    LIMIT 1;
                ELSE
                    SELECT d.donor_id INTO d_id
                    FROM Donor d
                    JOIN Donor_Resource_Types dr ON d.donor_id = dr.donor_id
                    WHERE d.is_available = TRUE 
                      AND d.city = p_city 
                      AND dr.resource_type = p_resource
                      AND d.blood_group = p_blood
                    LIMIT 1;
                END IF;
                
                IF d_id IS NOT NULL THEN
                    INSERT INTO Match_Record (patient_id, donor_id, resource_type, status)
                    VALUES (p_id, d_id, p_resource, 'confirmed');
                    
                    UPDATE Donor SET is_available = FALSE WHERE donor_id = d_id;
                END IF;
                
            END LOOP;
            
            CLOSE patient_cursor;
        END;
        """
        cursor.execute(cursor_proc)
        
        conn.commit()
        print("Database perfectly restored and updated!")
        
    except Exception as e:
        conn.rollback()
        print(f"Error: {e}")
    finally:
        cursor.close()
        conn.close()

if __name__ == "__main__":
    restore_database()
