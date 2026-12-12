import os
from dotenv import load_dotenv
load_dotenv()
class Config:
    SECRET_KEY = os.getenv("SECRET_KEY", "esports-secret-key")
    DB_SERVER = os.getenv("DB_SERVER", r".\SQLEXPRESS")
    DB_NAME = os.getenv("DB_NAME", "EsportsTournamentDB")
    DB_DRIVER = "ODBC Driver 17 for SQL Server"
