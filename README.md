# student-performance-analytics-System
A Flask web app for student performance analytics with role-based dashboards (Admin, Faculty, Student). Authentication and user management are stored in SQL Server via ODBC.
Features
Role-based login and dashboards (Admin, Faculty, Student).
Admin user management with automatic database bootstrap.
SQL Server-backed authentication and user table.
Requirements
Python 3.9+ (recommended).
SQL Server and the ODBC Driver 17 for SQL Server installed.
Setup
Create and activate a Python 3.12 virtual environment:
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
Install dependencies:
pip install -r requirements.txt
Create a .env file in the project root with the variables below.
Environment Variables
Use these keys in .env (example values shown):

FLASK_ENV=development
FLASK_SECRET_KEY=replace-with-a-strong-secret

# SQL Server configuration
SQL_SERVER=localhost\\SQLEXPRESS
SQL_DATABASE=StudentPerformanceAnalyticsDB

# MongoDB configuration (reserved for future use)
MONGO_URI=mongodb://localhost:27017/
MONGO_DATABASE=StudentPerformanceAnalyticsDB
Notes:

The SQL Server connection uses Trusted_Connection=yes, so Windows authentication is expected. SQL_USER and SQL_PASSWORD are not used.
The app creates a Users table on startup if it does not exist.
Running the App
From the project root:

python app.py
The server runs at http://localhost:5000.

Default Admin Login
On first run, the app seeds a default admin account:

Username: admin
Password: admin123
Change this account after the first login.
Requirements
Python 3.9+ (recommended).
SQL Server and the ODBC Driver 17 for SQL Server installed.
Setup
Create and activate a Python 3.12 virtual environment:
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
Install dependencies:
pip install -r requirements.txt
Create a .env file in the project root with the variables below.
Environment Variables
Use these keys in .env (example values shown):

FLASK_ENV=development
FLASK_SECRET_KEY=replace-with-a-strong-secret

# SQL Server configuration
SQL_SERVER=localhost\\SQLEXPRESS
SQL_DATABASE=StudentPerformanceAnalyticsDB

# MongoDB configuration (reserved for future use)
MONGO_URI=mongodb://localhost:27017/
MONGO_DATABASE=StudentPerformanceAnalyticsDB
Notes:

The SQL Server connection uses Trusted_Connection=yes, so Windows authentication is expected. SQL_USER and SQL_PASSWORD are not used.
The app creates a Users table on startup if it does not exist.
Running the App
From the project root:

python app.py
The server runs at http://localhost:5000.

Default Admin Login
On first run, the app seeds a default admin account:

Username: admin
Password: admin123
Change this account after the first login.

Verify ODBC Driver (Optional)
You can list available ODBC drivers with:

python test.py
If ODBC Driver 17 for SQL Server does not appear, install it and try again.

Verify ODBC Driver (Optional)
You can list available ODBC drivers with:

python test.py
If ODBC Driver 17 for SQL Server does not appear, install it and try again.
