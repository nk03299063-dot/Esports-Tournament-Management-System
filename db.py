import pyodbc
from config import Config

def get_db_connection():
    connection_string = (
        f"DRIVER={{{Config.DB_DRIVER}}};"
        f"SERVER={Config.DB_SERVER};"
        f"DATABASE={Config.DB_NAME};"
        "Trusted_Connection=yes;"
        "TrustServerCertificate=yes;"
    )

    try:
        connection = pyodbc.connect(connection_string)
        return connection
    except pyodbc.Error as error:
        print("Database Connection Error:", error)
        return None