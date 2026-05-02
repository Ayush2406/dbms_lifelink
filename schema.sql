USE lifelink;

-- Drop existing tables and procedures to start fresh
DROP PROCEDURE IF EXISTS AssignBestDonors;
DROP TRIGGER IF EXISTS after_donation_record_insert;
DROP TRIGGER IF EXISTS after_match_record_insert;
DROP TABLE IF EXISTS Match_Record;
DROP TABLE IF EXISTS Donation_Record;
DROP TABLE IF EXISTS Center_Inventory;
DROP TABLE IF EXISTS Donation_Center;
DROP TABLE IF EXISTS Patient;
DROP TABLE IF EXISTS Donor_Resource_Types;
DROP TABLE IF EXISTS Donor;

-- 1. Create Tables
CREATE TABLE Donor (
    donor_id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    blood_group VARCHAR(5) NOT NULL,
    hla_type VARCHAR(20),
    city VARCHAR(50) NOT NULL,
    phone VARCHAR(15) NOT NULL,
    is_available BOOLEAN DEFAULT TRUE,
    last_donation_date DATE
);

CREATE TABLE Donor_Resource_Types (
    donor_id INT,
    resource_type VARCHAR(50) NOT NULL,
    PRIMARY KEY (donor_id, resource_type),
    FOREIGN KEY (donor_id) REFERENCES Donor(donor_id) ON DELETE CASCADE
);

CREATE TABLE Patient (
    patient_id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    blood_grp_needed VARCHAR(5),
    resource_needed VARCHAR(50) NOT NULL,
    hla_type_needed VARCHAR(20),
    city VARCHAR(50) NOT NULL,
    phone VARCHAR(15) NOT NULL,
    urgency INT DEFAULT 1, -- Higher is more urgent
    status VARCHAR(20) DEFAULT 'pending'
);

CREATE TABLE Donation_Center (
    center_id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    city VARCHAR(50) NOT NULL,
    phone VARCHAR(15),
    type VARCHAR(50)
);

CREATE TABLE Center_Inventory (
    inventory_id INT AUTO_INCREMENT PRIMARY KEY,
    center_id INT,
    resource_type VARCHAR(50) NOT NULL,
    blood_group VARCHAR(5),
    units_available INT DEFAULT 0,
    FOREIGN KEY (center_id) REFERENCES Donation_Center(center_id) ON DELETE CASCADE
);

CREATE TABLE Donation_Record (
    record_id INT AUTO_INCREMENT PRIMARY KEY,
    donor_id INT,
    center_id INT,
    resource_type VARCHAR(50) NOT NULL,
    donation_date DATE NOT NULL,
    FOREIGN KEY (donor_id) REFERENCES Donor(donor_id) ON DELETE CASCADE,
    FOREIGN KEY (center_id) REFERENCES Donation_Center(center_id) ON DELETE CASCADE
);

CREATE TABLE Match_Record (
    match_id INT AUTO_INCREMENT PRIMARY KEY,
    patient_id INT,
    donor_id INT,
    resource_type VARCHAR(50) NOT NULL,
    status VARCHAR(20) DEFAULT 'matched',
    FOREIGN KEY (patient_id) REFERENCES Patient(patient_id) ON DELETE CASCADE,
    FOREIGN KEY (donor_id) REFERENCES Donor(donor_id) ON DELETE CASCADE
);

-- 2. Create Triggers
DELIMITER //

-- Trigger 1: Update last_donation_date in Donor after a donation
CREATE TRIGGER after_donation_record_insert
AFTER INSERT ON Donation_Record
FOR EACH ROW
BEGIN
    UPDATE Donor 
    SET last_donation_date = NEW.donation_date 
    WHERE donor_id = NEW.donor_id;
END;
//

-- Trigger 2: Update Patient status to 'fulfilled' after a match
CREATE TRIGGER after_match_record_insert
AFTER INSERT ON Match_Record
FOR EACH ROW
BEGIN
    UPDATE Patient 
    SET status = 'fulfilled' 
    WHERE patient_id = NEW.patient_id;
END;
//

-- 3. Create Procedure with Cursor
CREATE PROCEDURE AssignBestDonors()
BEGIN
    DECLARE done INT DEFAULT FALSE;
    DECLARE p_id INT;
    DECLARE p_city VARCHAR(50);
    DECLARE p_blood VARCHAR(5);
    DECLARE p_hla VARCHAR(20);
    DECLARE p_resource VARCHAR(50);
    
    DECLARE d_id INT;
    
    -- Cursor for patients needing matches, ordered by urgency
    DECLARE patient_cursor CURSOR FOR 
        SELECT patient_id, city, blood_grp_needed, hla_type_needed, resource_needed 
        FROM Patient 
        WHERE status = 'pending' 
        ORDER BY urgency DESC;
        
    DECLARE CONTINUE HANDLER FOR NOT FOUND SET done = TRUE;
    
    OPEN patient_cursor;
    
    read_loop: LOOP
        FETCH patient_cursor INTO p_id, p_city, p_blood, p_hla, p_resource;
        IF done THEN
            LEAVE read_loop;
        END IF;
        
        SET d_id = NULL;
        
        -- Matching Logic
        IF p_resource = 'Bone Marrow' THEN
            -- Bone Marrow requires HLA match
            SELECT d.donor_id INTO d_id
            FROM Donor d
            JOIN Donor_Resource_Types dr ON d.donor_id = dr.donor_id
            WHERE d.is_available = TRUE 
              AND d.city = p_city 
              AND dr.resource_type = p_resource
              AND d.hla_type = p_hla
            LIMIT 1;
        ELSEIF p_resource = 'Plasma' THEN
            -- Plasma ignores strict blood match
            SELECT d.donor_id INTO d_id
            FROM Donor d
            JOIN Donor_Resource_Types dr ON d.donor_id = dr.donor_id
            WHERE d.is_available = TRUE 
              AND d.city = p_city 
              AND dr.resource_type = p_resource
            LIMIT 1;
        ELSE
            -- Blood/Platelets requires strict blood match
            SELECT d.donor_id INTO d_id
            FROM Donor d
            JOIN Donor_Resource_Types dr ON d.donor_id = dr.donor_id
            WHERE d.is_available = TRUE 
              AND d.city = p_city 
              AND dr.resource_type = p_resource
              AND d.blood_group = p_blood
            LIMIT 1;
        END IF;
        
        -- If a donor was found, create a match
        IF d_id IS NOT NULL THEN
            INSERT INTO Match_Record (patient_id, donor_id, resource_type, status)
            VALUES (p_id, d_id, p_resource, 'matched');
            
            -- Make donor unavailable
            UPDATE Donor SET is_available = FALSE WHERE donor_id = d_id;
        END IF;
        
    END LOOP;
    
    CLOSE patient_cursor;
END;
//
DELIMITER ;

-- Insert some dummy centers
INSERT INTO Donation_Center (name, city, phone, type) VALUES
('City General Hospital', 'New York', '555-0101', 'hospital'),
('LifeBlood Clinic', 'London', '555-0202', 'blood_bank');

INSERT INTO Center_Inventory (center_id, resource_type, blood_group, units_available) VALUES
(1, 'Blood', 'O+', 15),
(2, 'Plasma', 'A-', 5);
