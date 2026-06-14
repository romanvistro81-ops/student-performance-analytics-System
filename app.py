import os
from flask import Flask, render_template, request, redirect, url_for, session, flash
from dotenv import load_dotenv
import core.auth as auth
import core.data_manager as data_manager
import core.ml_engine as ml_engine
import core.charts as charts

load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv("FLASK_SECRET_KEY", "academic-fallback-key")

# Database schema check and default admin seeding
try:
    auth.initialize_database()
except Exception as e:
    print(f"[CRITICAL] Database setup failed: {e}")

@app.route('/', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        # Validate credentials and discover role dynamically
        success, result = auth.verify_user(username, password)
        if success:
            session['user_name'] = username
            session['user_role'] = result  # Holds 'Admin', 'Faculty', or 'Student'
            return redirect(url_for(f'{result.lower()}_dashboard'))
        
        flash(result, 'error')  
                
    return render_template('login.html')
    
@app.route('/dashboard/student', methods=['GET'])
def student_dashboard():
    if session.get('user_role') != 'Student':
        return redirect(url_for('login'))

    username = session.get('username') or session.get('user_name')

    # Query this student's performance record from the database
    try:
        conn = auth.get_db_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT Attendance, QuizScore, MidtermScore, FinalScore, RiskStatus
            FROM   StudentRecords
            WHERE  StudentID = ?
        """, (username,))
        row = cursor.fetchone()
        conn.close()
    except Exception as e:
        print(f"[ERROR] Could not fetch student record: {e}")
        row = None

    # Build a clean dictionary if a record exists, otherwise pass None
    if row:
        record = {
            'attendance':   row[0],
            'quiz_score':   row[1],
            'midterm':      row[2],
            'final':        row[3],
            'risk_status':  row[4],
        }
    else:
        record = None

    feedback_text = data_manager.get_student_feedback(username)

    return render_template(
        'student/student.html',
        user_name=username,
        active_page='student_overview',
        record=record,
        feedback_text=feedback_text
    )

@app.route('/dashboard/faculty')
def faculty_dashboard():
    if session.get('user_role') != 'Faculty':
        return redirect(url_for('login'))

    faculty_username = session.get('username') or session.get('user_name') # Using session.get('username') as requested, with fallback to user_name just in case

    total_students = data_manager.get_total_student_count(faculty_username)

    # Fetch the live roster and generate the analytics JSON payload
    roster     = data_manager.get_faculty_student_roster(faculty_username)
    analytics_json = charts.prepare_dashboard_analytics(roster)

    return render_template(
        'faculty/faculty.html',
        user_name=session.get('user_name'),
        active_page='faculty_overview',
        total_students=total_students,
        analytics_json=analytics_json
    )

@app.route('/dashboard/faculty/students', methods=['GET'])
def faculty_students():
    if session.get('user_role') != 'Faculty':
        return redirect(url_for('login'))

    faculty_username = session.get('username') or session.get('user_name')

    # Fetch the full roster (students + any uploaded performance data)
    roster = data_manager.get_faculty_student_roster(faculty_username)
    return render_template(
        'faculty/faculty_students.html',
        user_name=session.get('user_name'),
        active_page='faculty_students',
        roster=roster
    )

@app.route('/dashboard/faculty/students/add', methods=['GET', 'POST'])
def faculty_add_student():
    if session.get('user_role') != 'Faculty':
        return redirect(url_for('login'))

    faculty_username = session.get('username') or session.get('user_name')

    if request.method == 'POST':
        student_username = request.form.get('student_username')
        student_password = request.form.get('student_password')
        success, message = data_manager.add_manual_student(student_username, student_password, faculty_username)
        flash(message, 'success' if success else 'error')
        return redirect(url_for('faculty_students'))

    return render_template(
        'faculty/add_student.html',
        user_name=session.get('user_name'),
        active_page='faculty_students'
    )

@app.route('/dashboard/faculty/students/upload', methods=['GET', 'POST'])
def faculty_upload_report():
    if session.get('user_role') != 'Faculty':
        return redirect(url_for('login'))

    faculty_username = session.get('username') or session.get('user_name')

    if request.method == 'POST':
        csv_file = request.files.get('csv_file')
        success, message = data_manager.process_and_save_csv(csv_file.stream, faculty_username)
        flash(message, 'success' if success else 'error')

        # Retrain the risk classifier automatically on fresh data
        if success:
            ml_engine.train_predictive_model()

        return redirect(url_for('faculty_students'))

    return render_template(
        'faculty/upload_report.html',
        user_name=session.get('user_name'),
        active_page='faculty_students'
    )

@app.route('/dashboard/faculty/students/feedback/<username>', methods=['GET', 'POST'])
def faculty_student_feedback(username):
    if session.get('user_role') != 'Faculty':
        return redirect(url_for('login'))

    faculty_username = session.get('username') or session.get('user_name')

    if request.method == 'POST':
        feedback_text = request.form.get('feedback_text', '')
        success, message = data_manager.save_or_update_feedback(username, faculty_username, feedback_text)
        flash(message, 'success' if success else 'error')
        return redirect(url_for('faculty_students'))

    # On GET, fetch existing feedback
    existing_feedback = data_manager.get_student_feedback(username)

    return render_template(
        'faculty/feedback.html',
        user_name=session.get('user_name'),
        active_page='faculty_students',
        student_username=username,
        existing_feedback=existing_feedback
    )

@app.route('/dashboard/admin')
def admin_dashboard():
    """Main administrative dashboard view rendering system statistics."""
    if session.get('user_role') != 'Admin':
        return redirect(url_for('login'))
        
    stats = auth.get_system_statistics()
    return render_template(
        'admin/admin_dashboard.html', 
        user_name=session.get('user_name'), 
        stats=stats, 
        active_page='overview'  # Syncs sidebar state highlight
    )

@app.route('/dashboard/admin/users', methods=['GET', 'POST'])
def admin_users():
    """Secondary administrative view managing the user registration form."""
    if session.get('user_role') != 'Admin':
        return redirect(url_for('login'))
        
    if request.method == 'POST':
        new_username = request.form.get('new_username')
        new_password = request.form.get('new_password')
        assigned_role = request.form.get('assigned_role')
        
        success, message = auth.create_user_profile(new_username, new_password, assigned_role)
        if success:
            flash(message, 'success')
        else:
            flash(message, 'error')
            
    return render_template(
        'admin/admin_users.html', 
        user_name=session.get('user_name'), 
        active_page='users'  # Syncs sidebar state highlight
    )

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True ,use_reloader=False)