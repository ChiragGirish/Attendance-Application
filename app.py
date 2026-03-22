from flask import Flask, request, jsonify, send_file, render_template
from datetime import datetime
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
import sqlite3
import os
from werkzeug.security import generate_password_hash, check_password_hash
import jwt
import datetime as dt

app = Flask(__name__)
app.config['SECRET_KEY'] = 'your-secret-key-change-this-in-production'

DB_NAME = "attendance.db"

# ---------------------- DATABASE SETUP ----------------------

def init_db():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    # Create employees table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS employees (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT UNIQUE NOT NULL,
        email TEXT UNIQUE NOT NULL,
        password_hash TEXT NOT NULL,
        role TEXT DEFAULT 'employee',
        created_at TEXT DEFAULT CURRENT_TIMESTAMP
    )
    ''')

    # Create attendance table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS attendance (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        employee_id INTEGER,
        employee_name TEXT,
        date TEXT,
        check_in TEXT,
        check_out TEXT,
        location TEXT,
        work_done TEXT,
        tasks TEXT,
        remarks TEXT,
        status TEXT DEFAULT 'present',
        FOREIGN KEY (employee_id) REFERENCES employees (id)
    )
    ''')

    # Create admin user if not exists
    cursor.execute("SELECT * FROM employees WHERE role='admin'")
    if not cursor.fetchone():
        admin_password = generate_password_hash('admin123')
        cursor.execute('''
            INSERT INTO employees (name, email, password_hash, role)
            VALUES (?, ?, ?, ?)
        ''', ('Admin', 'admin@company.com', admin_password, 'admin'))

    conn.commit()
    conn.close()

init_db()

# ---------------------- AUTHENTICATION HELPERS ----------------------

def generate_token(employee_id, name, role):
    payload = {
        'employee_id': employee_id,
        'name': name,
        'role': role,
        'exp': datetime.now() + dt.timedelta(days=1)
    }
    return jwt.encode(payload, app.config['SECRET_KEY'], algorithm='HS256')

def verify_token(token):
    try:
        payload = jwt.decode(token, app.config['SECRET_KEY'], algorithms=['HS256'])
        return payload
    except jwt.ExpiredSignatureError:
        return None
    except jwt.InvalidTokenError:
        return None

# ---------------------- AUTHENTICATION ROUTES ----------------------

@app.route('/register', methods=['POST'])
def register():
    data = request.json
    name = data.get('name')
    email = data.get('email')
    password = data.get('password')

    if not all([name, email, password]):
        return jsonify({'error': 'Name, email, and password are required'}), 400

    password_hash = generate_password_hash(password)

    try:
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO employees (name, email, password_hash)
            VALUES (?, ?, ?)
        ''', (name, email, password_hash))
        conn.commit()
        conn.close()
        return jsonify({'message': 'Employee registered successfully'})
    except sqlite3.IntegrityError:
        return jsonify({'error': 'Email or name already exists'}), 400

@app.route('/login', methods=['POST'])
def login():
    data = request.json
    email = data.get('email')
    password = data.get('password')

    if not all([email, password]):
        return jsonify({'error': 'Email and password are required'}), 400

    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute('SELECT id, name, password_hash, role FROM employees WHERE email=?', (email,))
    employee = cursor.fetchone()
    conn.close()

    if employee and check_password_hash(employee[2], password):
        token = generate_token(employee[0], employee[1], employee[3])
        return jsonify({
            'token': token,
            'employee': {
                'id': employee[0],
                'name': employee[1],
                'role': employee[3]
            }
        })
    return jsonify({'error': 'Invalid credentials'}), 401

# ---------------------- CHECK-IN ----------------------

@app.route('/checkin', methods=['POST'])
def checkin():
    auth_header = request.headers.get('Authorization')
    if not auth_header or not auth_header.startswith('Bearer '):
        return jsonify({'error': 'Authorization token required'}), 401

    token = auth_header.split(' ')[1]
    payload = verify_token(token)
    if not payload:
        return jsonify({'error': 'Invalid or expired token'}), 401

    data = request.json
    location = data.get('location', 'Office')

    employee_id = payload['employee_id']
    employee_name = payload['name']
    date = datetime.now().strftime("%Y-%m-%d")
    check_in = datetime.now().strftime("%H:%M:%S")

    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    # Prevent multiple check-ins
    cursor.execute("SELECT * FROM attendance WHERE employee_id=? AND date=?", (employee_id, date))
    if cursor.fetchone():
        conn.close()
        return jsonify({"error": "Already checked in today"}), 400

    cursor.execute('''
        INSERT INTO attendance (employee_id, employee_name, date, check_in, location)
        VALUES (?, ?, ?, ?, ?)
    ''', (employee_id, employee_name, date, check_in, location))

    conn.commit()
    conn.close()

    return jsonify({"message": "Check-in successful"})

# ---------------------- CHECK-OUT ----------------------

@app.route('/checkout', methods=['POST'])
def checkout():
    auth_header = request.headers.get('Authorization')
    if not auth_header or not auth_header.startswith('Bearer '):
        return jsonify({'error': 'Authorization token required'}), 401

    token = auth_header.split(' ')[1]
    payload = verify_token(token)
    if not payload:
        return jsonify({'error': 'Invalid or expired token'}), 401

    data = request.json
    work_done = data.get('work_done')
    tasks = data.get('tasks')
    remarks = data.get('remarks', '')

    # Validation
    if not work_done or not tasks:
        return jsonify({"error": "Work done and tasks are required"}), 400

    employee_id = payload['employee_id']
    date = datetime.now().strftime("%Y-%m-%d")
    check_out = datetime.now().strftime("%H:%M:%S")

    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute('''
        UPDATE attendance
        SET check_out=?, work_done=?, tasks=?, remarks=?
        WHERE employee_id=? AND date=?
    ''', (check_out, work_done, tasks, remarks, employee_id, date))

    conn.commit()
    conn.close()

    return jsonify({"message": "Check-out successful with work update"})

# ---------------------- GET ATTENDANCE ----------------------

@app.route('/attendance', methods=['GET'])
def get_attendance():
    auth_header = request.headers.get('Authorization')
    if not auth_header or not auth_header.startswith('Bearer '):
        return jsonify({'error': 'Authorization token required'}), 401

    token = auth_header.split(' ')[1]
    payload = verify_token(token)
    if not payload:
        return jsonify({'error': 'Invalid or expired token'}), 401

    employee_id = payload['employee_id']
    role = payload['role']

    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    if role == 'admin':
        cursor.execute("SELECT * FROM attendance ORDER BY date DESC, check_in DESC")
    else:
        cursor.execute("SELECT * FROM attendance WHERE employee_id=? ORDER BY date DESC, check_in DESC", (employee_id,))

    rows = cursor.fetchall()
    conn.close()

    data = []
    for row in rows:
        data.append({
            "id": row[0],
            "employee_id": row[1],
            "employee_name": row[2],
            "date": row[3],
            "check_in": row[4],
            "check_out": row[5],
            "location": row[6],
            "work_done": row[7],
            "tasks": row[8],
            "remarks": row[9],
            "status": row[10]
        })

    return jsonify(data)

# ---------------------- EMPLOYEE MANAGEMENT (ADMIN ONLY) ----------------------

@app.route('/employees', methods=['GET'])
def get_employees():
    auth_header = request.headers.get('Authorization')
    if not auth_header or not auth_header.startswith('Bearer '):
        return jsonify({'error': 'Authorization token required'}), 401

    token = auth_header.split(' ')[1]
    payload = verify_token(token)
    if not payload or payload['role'] != 'admin':
        return jsonify({'error': 'Admin access required'}), 403

    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("SELECT id, name, email, role, created_at FROM employees")
    employees = cursor.fetchall()
    conn.close()

    data = []
    for emp in employees:
        data.append({
            'id': emp[0],
            'name': emp[1],
            'email': emp[2],
            'role': emp[3],
            'created_at': emp[4]
        })

    return jsonify(data)

# ---------------------- PDF GENERATION ----------------------

@app.route('/generate-pdf', methods=['GET'])
def generate_pdf():
    auth_header = request.headers.get('Authorization')
    if not auth_header or not auth_header.startswith('Bearer '):
        return jsonify({'error': 'Authorization token required'}), 401

    token = auth_header.split(' ')[1]
    payload = verify_token(token)
    if not payload or payload['role'] != 'admin':
        return jsonify({'error': 'Admin access required'}), 403

    start_date = request.args.get('start_date')
    end_date = request.args.get('end_date')
    employee_id = request.args.get('employee_id')

    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    query = "SELECT * FROM attendance WHERE 1=1"
    params = []

    if start_date:
        query += " AND date >= ?"
        params.append(start_date)
    if end_date:
        query += " AND date <= ?"
        params.append(end_date)
    if employee_id:
        query += " AND employee_id = ?"
        params.append(employee_id)

    query += " ORDER BY date DESC"

    cursor.execute(query, params)
    rows = cursor.fetchall()
    conn.close()

    file_path = f"attendance_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
    doc = SimpleDocTemplate(file_path, pagesize=letter)
    styles = getSampleStyleSheet()

    # Custom styles
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=16,
        spaceAfter=30,
    )

    content = []

    # Title
    title = Paragraph("Employee Attendance Report", title_style)
    content.append(title)
    content.append(Spacer(1, 12))

    if rows:
        # Table data
        table_data = [['Employee', 'Date', 'Check-in', 'Check-out', 'Location', 'Work Done', 'Tasks']]

        for row in rows:
            table_data.append([
                row[2],  # employee_name
                row[3],  # date
                row[4] or 'N/A',  # check_in
                row[5] or 'N/A',  # check_out
                row[6] or 'N/A',  # location
                row[7] or 'N/A',  # work_done
                row[8] or 'N/A'   # tasks
            ])

        # Create table
        table = Table(table_data)
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 12),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))

        content.append(table)
    else:
        content.append(Paragraph("No attendance records found.", styles["Normal"]))

    doc.build(content)

    return send_file(file_path, as_attachment=True, download_name=file_path)

# ---------------------- DASHBOARD STATS ----------------------

@app.route('/dashboard-stats', methods=['GET'])
def dashboard_stats():
    auth_header = request.headers.get('Authorization')
    if not auth_header or not auth_header.startswith('Bearer '):
        return jsonify({'error': 'Authorization token required'}), 401

    token = auth_header.split(' ')[1]
    payload = verify_token(token)
    if not payload:
        return jsonify({'error': 'Invalid or expired token'}), 401

    employee_id = payload['employee_id']
    role = payload['role']

    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    current_month = datetime.now().strftime("%Y-%m")

    if role == 'admin':
        # Total employees
        cursor.execute("SELECT COUNT(*) FROM employees")
        total_employees = cursor.fetchone()[0]

        # Today's attendance
        today = datetime.now().strftime("%Y-%m-%d")
        cursor.execute("SELECT COUNT(*) FROM attendance WHERE date=?", (today,))
        today_attendance = cursor.fetchone()[0]

        # This month's attendance
        cursor.execute("SELECT COUNT(*) FROM attendance WHERE date LIKE ?", (f"{current_month}%",))
        month_attendance = cursor.fetchone()[0]

        stats = {
            'total_employees': total_employees,
            'today_attendance': today_attendance,
            'month_attendance': month_attendance
        }
    else:
        # Employee's own stats
        cursor.execute("SELECT COUNT(*) FROM attendance WHERE employee_id=? AND date LIKE ?", (employee_id, f"{current_month}%"))
        month_attendance = cursor.fetchone()[0]

        cursor.execute("SELECT COUNT(*) FROM attendance WHERE employee_id=?", (employee_id,))
        total_days = cursor.fetchone()[0]

        stats = {
            'month_attendance': month_attendance,
            'total_days': total_days
        }

    conn.close()
    return jsonify(stats)

# ---------------------- WEB INTERFACE ROUTES ----------------------

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/login')
def login_page():
    return render_template('login.html')

@app.route('/dashboard')
def dashboard():
    return render_template('dashboard.html')

@app.route('/admin')
def admin():
    return render_template('admin.html')

# ---------------------- RUN SERVER ----------------------

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)