# 🎓 Student Performance Analytics System

A Flask-based web application designed to manage and analyze student performance through role-based dashboards for **Admin, Faculty, and Students**.

The application provides secure authentication, user management, and SQL Server database integration using ODBC.

## 🚀 Features

- **Role-Based Authentication:** Separate login access for Admin, Faculty, and Students.
- **Admin Dashboard:** Manage users and access administrative functionality.
- **Faculty Dashboard:** Dedicated dashboard for faculty members.
- **Student Dashboard:** Dedicated dashboard for students.
- **User Management:** Admin can manage users through the application.
- **SQL Server Integration:** Store authentication and user information in Microsoft SQL Server.
- **Automatic Database Bootstrap:** Automatically creates the Users table if it does not exist.
- **MongoDB Configuration:** Environment variables reserved for future MongoDB integration.

## 🛠️ Technologies Used

| Technology | Purpose |
|---|---|
| Python | Backend Programming |
| Flask | Web Application Framework |
| Microsoft SQL Server | Database Management |
| ODBC Driver 17 | SQL Server Connectivity |
| pyodbc | Database Connectivity |
| HTML, CSS, JavaScript | Frontend (if used in templates) |
| python-dotenv | Environment Variable Management |
| MongoDB | Reserved for Future Integration |

## 📋 Requirements

Before running the project, make sure you have:

- Python 3.9 or higher (Python 3.12 recommended).
- Microsoft SQL Server.
- Microsoft ODBC Driver 17 for SQL Server.
- Windows Authentication enabled for SQL Server.
- Git (optional, for cloning the repository).

## ⚙️ Installation & Setup

### 1. Clone the Repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
```

### 2. Navigate to the Project Directory

```bash
cd student-performance-analytics-System
```

### 3. Create a Virtual Environment

```bash
py -3.12 -m venv .venv
```

### 4. Activate Virtual Environment

```powershell
.\.venv\Scripts\Activate.ps1
```

### 5. Install Dependencies

```bash
pip install -r requirements.txt
```

### 6. Configure Environment Variables

Create a `.env` file in the project root directory.

Add the following configuration:

```env
FLASK_ENV=development
FLASK_SECRET_KEY=replace-with-a-strong-secret

# SQL Server Configuration
SQL_SERVER=localhost\SQLEXPRESS
SQL_DATABASE=StudentPerformanceAnalyticsDB

# MongoDB Configuration (Reserved for Future Use)
MONGO_URI=mongodb://localhost:27017/
MONGO_DATABASE=StudentPerformanceAnalyticsDB
```

**Important:** Replace the Flask secret key with a strong, unique secret before using the application.

## 🗄️ Database Configuration

This project uses Microsoft SQL Server as its primary database.

**Database Details:**

- Database Name: `StudentPerformanceAnalyticsDB`
- Authentication: Windows Authentication
- Connection: `Trusted_Connection=yes`
- ODBC Driver: ODBC Driver 17 for SQL Server

### Automatic Database Setup

The application automatically creates a `Users` table on startup if it does not already exist.

**Note:** SQL_USER and SQL_PASSWORD are not required because the application uses Windows Authentication.

## ▶️ Running the Application

After completing the installation and configuration, run:

```bash
python app.py
```

The application will be available at:

```text
http://localhost:5000
```

Open the URL in your web browser to access the application.

## 🔐 Default Admin Login

On the first run, the application seeds a default administrator account.

| Field | Default Value |
|---|---|
| Username | `admin` |
| Password | `admin123` |

**Security Notice:** Change the default administrator password immediately after your first login.

## 🧪 Verify ODBC Driver (Optional)

To check whether the required ODBC driver is installed, run:

```bash
python test.py
```

If ODBC Driver 17 for SQL Server does not appear, install the required driver before running the application.

## 📂 Project Structure

```text
student-performance-analytics-System/
│
├── app.py
├── test.py
├── requirements.txt
├── .env
│
├── templates/
│   └── HTML templates
│
├── static/
│   ├── css/
│   ├── js/
│   └── images/
│
└── README.md
```

*Note: The directory structure above is illustrative. Adjust it according to your actual project files.*

## 🔮 Future Improvements

- Advanced student performance reports.
- Data visualization and analytics.
- Attendance tracking.
- Grade and result management.
- MongoDB integration.
- Exportable student performance reports.

## 👨‍💻 Author

**Roman Vistro**

Python Developer | Aspiring Data Scientist | Machine Learning Enthusiast

**GitHub:** https://github.com/romanvistro81-ops

---

⭐ If you find this project useful, consider giving it a star on GitHub!

**Thank you for exploring Student Performance Analytics System!**
