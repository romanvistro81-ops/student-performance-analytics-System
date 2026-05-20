import os
from flask import Flask, render_template, request, redirect, url_for, session, flash
from dotenv import load_dotenv
import core.auth as auth

load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv("FLASK_SECRET_KEY", "academic-fallback-key")

# System database schema check and automated admin seeding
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
    
@app.route('/dashboard/student')
def student_dashboard():
    if session.get('user_role') != 'Student':
        return redirect(url_for('login'))
    return render_template(
        'student.html', 
        user_name=session.get('user_name'), 
        active_page='student_overview'
    )

@app.route('/dashboard/faculty')
def faculty_dashboard():
    if session.get('user_role') != 'Faculty':
        return redirect(url_for('login'))
    return render_template(
        'faculty.html', 
        user_name=session.get('user_name'), 
        active_page='faculty_overview'
    )
@app.route('/dashboard/admin')
def admin_dashboard():
    """Main administrative dashboard view rendering system statistics."""
    if session.get('user_role') != 'Admin':
        return redirect(url_for('login'))
        
    stats = auth.get_system_statistics()
    return render_template(
        'admin_dashboard.html', 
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
        'admin_users.html', 
        user_name=session.get('user_name'), 
        active_page='users'  # Syncs sidebar state highlight
    )

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)