import os
from dotenv import load_dotenv
load_dotenv()

import pandas as pd
from core.auth import get_db_connection, hash_password
from core.ml_engine import predict_student_risk

from pymongo import MongoClient
import datetime

MONGO_URI = os.getenv('MONGO_URI', 'mongodb://localhost:27017/')
mongo_client = MongoClient(MONGO_URI)
mongo_db = mongo_client[os.getenv('MONGO_DB_NAME', 'StudentPerformanceDB')]
feedback_collection = mongo_db['reviews']

# ---------------------------------------------------------------------------
# Add a single student account manually (Faculty Portal form)
# ---------------------------------------------------------------------------
def add_manual_student(username, password, faculty_username):
    """Insert one new student row into the Users table."""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        hashed = hash_password(password)
        cursor.execute(
            "INSERT INTO Users (Username, PasswordHash, Role, FacultyID) VALUES (?, ?, 'Student', ?)",
            (username, hashed, faculty_username)
        )
        conn.commit()
        conn.close()
        return True, f"Student '{username}' added successfully."
    except Exception as e:
        return False, f"Failed to add student: {str(e)}"


# ---------------------------------------------------------------------------
# Fetch every student + their performance record for the faculty roster table
# ---------------------------------------------------------------------------
def get_faculty_student_roster(faculty_username):
    """
    LEFT JOIN Users and StudentRecords so every student appears in the list,
    even those who have not had a CSV uploaded yet (their score fields = None).
    """
    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT
                u.Id,
                u.Username,
                sr.Attendance,
                sr.QuizScore,
                sr.MidtermScore,
                sr.FinalScore,
                sr.RiskStatus
            FROM   Users u
            LEFT JOIN StudentRecords sr ON sr.StudentID = u.Username
            WHERE  u.Role = 'Student' AND u.FacultyID = ?
            ORDER  BY u.Id
        """, (faculty_username,))
        rows = cursor.fetchall()
        conn.close()

        roster = []
        for row in rows:
            roster.append({
                'id':          row[0],
                'username':    row[1],
                'attendance':  row[2],
                'quiz_score':  row[3],
                'midterm':     row[4],
                'final':       row[5],
                'risk_status': row[6],
            })
        return roster
    except Exception:
        return []


# ---------------------------------------------------------------------------
# Count total registered students (used by the faculty overview card)
# ---------------------------------------------------------------------------
def get_total_student_count(faculty_username):
    """Return the total number of Student accounts in the Users table."""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM Users WHERE Role = 'Student' AND FacultyID = ?", (faculty_username,))
        count = cursor.fetchone()[0]
        conn.close()
        return count
    except Exception:
        return 0




# ---------------------------------------------------------------------------
# Read an uploaded CSV stream and upsert rows into StudentRecords
# ---------------------------------------------------------------------------
def process_and_save_csv(file_stream, faculty_username):
    """
    Parse the uploaded CSV and save/update each student's performance record.
    RiskStatus is NOT read from the file — it is predicted automatically by
    the ML engine for every row.

    Expected CSV columns:
        StudentID    — the auto-generated integer Id from the Users table
        Attendance   — integer 0-100
        QuizScore    — integer 0-100
        MidtermScore — integer 0-100
        FinalScore   — integer 0-100

    Steps per row:
        a. Look up the Username in Users where Users.Id = StudentID and FacultyID = faculty_username.
        b. Predict RiskStatus using the ML engine.
        c. If a StudentRecords row already exists → UPDATE. Otherwise → INSERT.
    """
    try:
        df = pd.read_csv(file_stream)
    except Exception as e:
        return False, f"Could not read CSV file: {str(e)}"

    required_columns = {'StudentID', 'Attendance', 'QuizScore', 'MidtermScore', 'FinalScore'}
    if not required_columns.issubset(df.columns):
        missing = required_columns - set(df.columns)
        return False, f"CSV is missing required columns: {missing}"

    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        saved   = 0
        skipped = 0

        for _, row in df.iterrows():
            student_id = int(row['StudentID'])

            # Step a: look up the text Username that matches this integer Id and is managed by this faculty
            cursor.execute(
                "SELECT Username FROM Users WHERE Id = ? AND Role = 'Student' AND FacultyID = ?",
                (student_id, faculty_username)
            )
            user_row = cursor.fetchone()

            if user_row is None:
                skipped += 1
                continue

            username = user_row[0]  # This is the FK used in StudentRecords

            # Step b: predict RiskStatus using the ML engine (no DB call inside)
            features = {
                'Attendance':   int(row['Attendance']),
                'QuizScore':    int(row['QuizScore']),
                'MidtermScore': int(row['MidtermScore']),
                'FinalScore':   int(row['FinalScore'])
            }
            predicted_status = predict_student_risk(features)

            # Step c: check whether a record already exists for this student
            cursor.execute(
                "SELECT StudentID FROM StudentRecords WHERE StudentID = ?",
                (username,)
            )
            exists = cursor.fetchone()

            if exists:
                # UPDATE the existing performance record
                cursor.execute("""
                    UPDATE StudentRecords
                    SET Attendance   = ?,
                        QuizScore    = ?,
                        MidtermScore = ?,
                        FinalScore   = ?,
                        RiskStatus   = ?
                    WHERE StudentID  = ?
                """, (
                    int(row['Attendance']),
                    int(row['QuizScore']),
                    int(row['MidtermScore']),
                    int(row['FinalScore']),
                    predicted_status,
                    username
                ))
            else:
                # INSERT a brand-new performance record
                cursor.execute("""
                    INSERT INTO StudentRecords
                        (StudentID, Attendance, QuizScore, MidtermScore, FinalScore, RiskStatus)
                    VALUES (?, ?, ?, ?, ?, ?)
                """, (
                    username,
                    int(row['Attendance']),
                    int(row['QuizScore']),
                    int(row['MidtermScore']),
                    int(row['FinalScore']),
                    predicted_status
                ))

            saved += 1

        conn.commit()
        conn.close()
        return True, f"CSV processed: {saved} record(s) saved, {skipped} row(s) skipped (unknown ID)."

    except Exception as e:
        return False, f"Database error while saving CSV: {str(e)}"

# ---------------------------------------------------------------------------
# MongoDB Feedback CRUD Operations
# ---------------------------------------------------------------------------
def save_or_update_feedback(student_username, faculty_username, feedback_text):
    try:
        feedback_collection.update_one(
            {'student_username': student_username},
            {
                '$set': {
                    'student_username': student_username,
                    'faculty_username': faculty_username,
                    'feedback_text': feedback_text,
                    'updated_at': datetime.datetime.utcnow()
                }
            },
            upsert=True
        )
        return True, "Feedback saved successfully."
    except Exception as e:
        print(f"[ERROR] MongoDB update failed: {e}")
        return False, "Failed to save feedback."

def get_student_feedback(student_username):
    try:
        doc = feedback_collection.find_one({'student_username': student_username})
        if doc:
            return str(doc.get('feedback_text', ''))
        return None
    except Exception as e:
        print(f"[ERROR] MongoDB read failed: {e}")
        return None
