ESPORTS TOURNAMENT MANAGEMENT SYSTEM - LOGIN & REGISTRATION UPDATE

WHAT WAS FIXED
1. Added Login and Register links to the public home page.
2. Added Login and Register links to the main navigation.
3. Added a complete Player Registration page.
4. Registration creates a Users row and a linked Players row in one database transaction.
5. Passwords are stored as secure Werkzeug password hashes, never as plain text.
6. Duplicate email addresses and mismatched/short passwords are rejected.
7. Login checks the stored password hash and loads the account role from Roles.
8. Management pages require a logged-in session. Home, Login and Register remain public.
9. Logout clears the session.

SETUP ON WINDOWS
1. Extract the project folder.
2. Open the folder in VS Code.
3. Make sure SQL Server Express and ODBC Driver 17 for SQL Server are installed.
4. In SSMS, make sure the EsportsTournamentDB database exists and its Roles, Users,
   and Players tables are present. The Roles table must contain a row named 'Player'.
   The supplied database/insert_data.sql inserts Admin, Player and Organizer roles.
   Do not run create_tables.sql again if these tables already exist.
5. Check .env and set DB_SERVER and DB_NAME to match your SQL Server instance.
6. Open a terminal in the project folder and run:
       py -m pip install -r requirements.txt
       py app.py
7. Open:
       http://127.0.0.1:5000
8. Click Register to create a new Player account, then log in with that email/password.

EXISTING ADMIN / ORGANIZER ACCOUNTS
The original insert_data.sql seeds example accounts with placeholder values such as
TEMP_HASH_ADMIN. Those are not valid passwords. To set a real password for an existing
account, run:
       py reset_password.py
   Enter the account email and a new password when prompted. Do not share the password.

IMPORTANT
- Public registration creates Player accounts only. Admin and Organizer accounts should
  be created/managed by an administrator in the database.
- Registration depends on the existing Users, Roles and Players table structure.
- The application uses SQL Server through pyodbc; SQLite is not supported by this project.
