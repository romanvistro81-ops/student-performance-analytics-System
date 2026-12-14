import os
import pyodbc
import hashlib
from dotenv import load_dotenv

load_dotenv()

def get_system_statistics():
    """Queries and returns total counts from the Users table for the admin dashboard."""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT Role, COUNT(*) FROM Users GROUP BY Role")
        rows = cursor.fetchall()
        conn.close()
        
        # Format metrics map
        stats = {'Faculty': 0, 'Student': 0}
        for row in rows:
            if row[0] in stats:
                stats[row[0]] = row[1]
        return stats
    except Exception:
        return {'Faculty': 0, 'Student': 0}

def get_db_connection():
    available_drivers = pyodbc.drivers()
    preferred_drivers = (
        "ODBC Driver 18 for SQL Server",
        "ODBC Driver 17 for SQL Server",
        "SQL Server",
    )
    driver = next(
        (name for name in preferred_drivers if name in available_drivers),
        None,
    )
    if driver is None:
        raise RuntimeError("No SQL Server ODBC driver is installed.")

    conn_str = (
        f"DRIVER={{{driver}}};"
        f"SERVER={os.getenv('SQL_SERVER')};"
        f"DATABASE={os.getenv('SQL_DATABASE')};"
        f"Trusted_Connection=yes;"
    )
    if driver != "SQL Server":
        conn_str += "TrustServerCertificate=yes;"
    return pyodbc.connect(conn_str)

def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

def initialize_database():
    conn = get_db_connection()
    cursor = conn.cursor()

    # Step 1: Create the Users table
    cursor.execute("""
        IF NOT EXISTS (SELECT * FROM sysobjects WHERE name='Users' AND xtype='U')
        CREATE TABLE Users (
            Id            INT           IDENTITY(1,1) PRIMARY KEY,
            Username      VARCHAR(50)   NOT NULL UNIQUE,
            PasswordHash  VARCHAR(64)   NOT NULL,
            Role          VARCHAR(20)   NOT NULL,
            FacultyID     VARCHAR(50)   NULL
        )
    """)
    conn.commit()

    # Migration: add FacultyID column if this table was created by an older version of this script
    cursor.execute("""
        IF NOT EXISTS (SELECT * FROM sys.columns WHERE object_id = OBJECT_ID('Users') AND name = 'FacultyID')
        BEGIN
            ALTER TABLE Users ADD FacultyID VARCHAR(50) NULL;
        END
    """)
    conn.commit()

    # Step 2: Create the StudentRecords table
    cursor.execute("""
        IF NOT EXISTS (SELECT * FROM sysobjects WHERE name='StudentRecords' AND xtype='U')
        CREATE TABLE StudentRecords (
            StudentID      VARCHAR(50)  PRIMARY KEY,
            Attendance     INT          NOT NULL,
            QuizScore      INT          NOT NULL,
            MidtermScore   INT          NOT NULL,
            FinalScore     INT          NOT NULL,
            RiskStatus     VARCHAR(20)  NOT NULL,

            FOREIGN KEY (StudentID) REFERENCES Users(Username) ON DELETE CASCADE,

            CONSTRAINT chk_Attendance    CHECK (Attendance    BETWEEN 0 AND 100),
            CONSTRAINT chk_QuizScore     CHECK (QuizScore     BETWEEN 0 AND 100),
            CONSTRAINT chk_MidtermScore  CHECK (MidtermScore  BETWEEN 0 AND 100),
            CONSTRAINT chk_FinalScore    CHECK (FinalScore    BETWEEN 0 AND 100),
            CONSTRAINT chk_RiskStatus    CHECK (RiskStatus    IN ('On Track', 'Needs Attention', 'Critical'))
        )
    """)
    conn.commit()

    # Migration: drop any old version of chk_RiskStatus and re-apply the correct three-value constraint
    cursor.execute("""
        IF EXISTS (SELECT * FROM sys.objects WHERE name='chk_RiskStatus' AND parent_object_id=OBJECT_ID('StudentRecords'))
        BEGIN
            ALTER TABLE StudentRecords DROP CONSTRAINT chk_RiskStatus;
        END
    """)
    conn.commit()

    cursor.execute("""
        ALTER TABLE StudentRecords
        ADD CONSTRAINT chk_RiskStatus CHECK (RiskStatus IN ('On Track', 'Needs Attention', 'Critical'));
    """)
    conn.commit()

    # Step 3: Seed the default admin user if one doesn't exist yet
    cursor.execute("SELECT Username FROM Users WHERE Username = 'admin'")
    if not cursor.fetchone():
        cursor.execute(
            "INSERT INTO Users (Username, PasswordHash, Role) VALUES ('admin', ?, 'Admin')",
            (hash_password("admin123"),)
        )
        conn.commit()

    conn.close()

def create_user_profile(username, password, role):
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        if role == 'Admin':
            conn.close()
            return False, "System restriction: Additional Admin allocation unauthorized."
            
        cursor.execute("SELECT Username FROM Users WHERE Username = ?", (username,))
        if cursor.fetchone():
            conn.close()
            return False, "Identifier already exists in database index."
        
        cursor.execute(
            "INSERT INTO Users (Username, PasswordHash, Role) VALUES (?, ?, ?)",
            (username, hash_password(password), role)
        )
        conn.commit()
        conn.close()
        return True, f"Successfully created {role} profile."
    except Exception as e:
        return False, f"Database write error: {str(e)}"

def verify_user(username, password):
    """Verifies credentials and extracts the authorized role automatically."""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        pwd_hash = hash_password(password)
        
        cursor.execute(
            "SELECT Role FROM Users WHERE Username = ? AND PasswordHash = ?",
            (username, pwd_hash)
        )
        row = cursor.fetchone()
        conn.close()
        
        if row:
            return True, row[0]  # Returns True and the actual role string ('Admin', 'Faculty', or 'Student')
        return False, "Invalid username or password credentials."
    except Exception as e:
        return False, f"Database connection failure: {str(e)}"