from getpass import getpass
from db import get_db_connection
from werkzeug.security import generate_password_hash

email = input("Account email: ").strip().lower()
password = getpass("Enter new password (minimum 8 characters): ")
confirm = getpass("Confirm new password: ")

if len(password) < 8:
    print("Password must contain at least 8 characters.")
elif password != confirm:
    print("Passwords do not match.")
else:
    connection = get_db_connection()
    if connection is None:
        print("Database connection failed. Check .env and SQL Server.")
    else:
        try:
            cursor = connection.cursor()
            cursor.execute(
                "UPDATE Users SET PasswordHash = ? WHERE LOWER(Email) = ?",
                (generate_password_hash(password), email),
            )
            if cursor.rowcount:
                connection.commit()
                print(f"Password updated successfully for {email}.")
            else:
                connection.rollback()
                print("Account not found. Check the email address.")
        except Exception as error:
            connection.rollback()
            print("Could not update password:", error)
        finally:
            connection.close()
