import mysql.connector

# Connect to database
conn = mysql.connector.connect(
    host="localhost",
    user="ayush",
    password="Ayush@123"
)
cursor = conn.cursor()

# 1. Read and execute the original schema.sql
with open("/home/ayush/Desktop/dbms_project/dbms_lifelink/DBMS-Project-LifeLink/LifeLink/schema.sql", "r") as f:
    schema_sql = f.read()

# Split by semicolon and execute
cursor.execute("DROP DATABASE IF EXISTS lifelink")
cursor.execute("CREATE DATABASE lifelink")
cursor.execute("USE lifelink")

# Need to split carefully, or just run it via command line.
