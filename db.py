import mysql.connector

conn = mysql.connector.connect(
    host="localhost",
    user="root",
    password="2025",
    database="expense_tracker"
)

cursor = conn.cursor(dictionary=True)