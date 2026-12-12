print("TEST STARTED")
from db import get_db_connection
connection = get_db_connection()
if connection:
    print("DATABASE CONNECTED")
    cursor = connection.cursor()
    cursor.execute("SELECT DB_NAME()")
    print("DATABASE NAME:", cursor.fetchone()[0])
    cursor.execute("""
        SELECT COLUMN_NAME
        FROM INFORMATION_SCHEMA.COLUMNS
        WHERE TABLE_SCHEMA = 'dbo'
        AND TABLE_NAME = 'Payments'
    """)
    print("PAYMENTS COLUMNS:")
    for row in cursor.fetchall():
        print(row[0])
    connection.close()
else:
    print("DATABASE CONNECTION FAILED")
print("TEST FINISHED")
