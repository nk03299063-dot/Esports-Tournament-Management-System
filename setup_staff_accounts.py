"""Create or reset the Admin and Organizer login accounts.

Run from the project root with: python setup_staff_accounts.py
This script never prints or stores plain-text passwords.
"""
from getpass import getpass
from db import get_db_connection
from werkzeug.security import generate_password_hash


def ask_account(role_name, default_email):
    email = input(f"{role_name} email [{default_email}]: ").strip().lower() or default_email
    while True:
        password = getpass(f"Set {role_name} password (minimum 8 characters): ")
        confirm = getpass("Confirm password: ")
        if len(password) < 8:
            print("Password must contain at least 8 characters. Try again.")
        elif password != confirm:
            print("Passwords do not match. Try again.")
        else:
            return email, generate_password_hash(password)


def main():
    print("\n=== ESPORTS ARENA | STAFF ACCOUNT SETUP ===")
    print("Create or reset the Admin and Organizer credentials.\n")
    accounts = [
        ("Admin", *ask_account("Admin", "admin@example.com")),
        ("Organizer", *ask_account("Organizer", "organizer@example.com")),
    ]

    connection = get_db_connection()
    if connection is None:
        print("Database connection failed. Check your .env and SQL Server settings.")
        return

    try:
        cursor = connection.cursor()
        for role_name, email, password_hash in accounts:
            cursor.execute("SELECT RoleID FROM Roles WHERE LOWER(RoleName) = LOWER(?)", (role_name,))
            role = cursor.fetchone()
            if role is None:
                cursor.execute("INSERT INTO Roles (RoleName) OUTPUT INSERTED.RoleID VALUES (?)", (role_name,))
                role = cursor.fetchone()
            role_id = role[0]

            cursor.execute("SELECT UserID FROM Users WHERE LOWER(Email) = ?", (email,))
            user = cursor.fetchone()
            if user:
                cursor.execute("UPDATE Users SET RoleID = ?, PasswordHash = ? WHERE UserID = ?",
                               (role_id, password_hash, user[0]))
                action = "updated"
            else:
                cursor.execute("INSERT INTO Users (RoleID, Email, PasswordHash) VALUES (?, ?, ?)",
                               (role_id, email, password_hash))
                action = "created"
            print(f"{role_name} account {action}: {email}")

        connection.commit()
        print("\nStaff accounts are ready. Sign in using the matching role on the Login page.")
    except Exception as error:
        connection.rollback()
        print("Could not configure staff accounts:", error)
    finally:
        connection.close()


if __name__ == "__main__":
    main()
