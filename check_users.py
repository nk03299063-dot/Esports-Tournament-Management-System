from db import get_db_connection

connection = get_db_connection()

if connection:
    cursor = connection.cursor()

    cursor.execute("""
        SELECT COLUMN_NAME, DATA_TYPE, IS_NULLABLE
        FROM INFORMATION_SCHEMA.COLUMNS
        WHERE TABLE_NAME = 'Users'
        ORDER BY ORDINAL_POSITION
    """)

    print("\nUSERS TABLE COLUMNS:")

    for row in cursor.fetchall():
        print(row)

    connection.close()
else:
    print("Database Connection Failed!")