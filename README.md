# Employee Attendance Management System

A comprehensive Flask-based attendance tracking system with SQLite database, PDF report generation, and a modern web interface.

## Features

### Employee Features
- ✅ Daily check-in/check-out with location tracking
- ✅ Task and work description logging
- ✅ Personal attendance history
- ✅ Real-time dashboard with statistics
- ✅ Secure JWT-based authentication

### Admin Features
- ✅ Complete employee management
- ✅ System-wide attendance monitoring
- ✅ PDF report generation with filters
- ✅ Analytics dashboard
- ✅ User role management

### Technical Features
- ✅ RESTful API endpoints
- ✅ SQLite database with proper relationships
- ✅ PDF generation using ReportLab
- ✅ Responsive Bootstrap UI
- ✅ JWT token authentication
- ✅ Password hashing with Werkzeug
- ✅ Input validation and error handling

## Installation

1. **Clone or download the project**
   ```bash
   cd your-project-directory
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the application**
   ```bash
   python app.py
   ```

4. **Access the application**
   - Open your browser and go to `http://localhost:5000`
   - Default admin credentials: `admin@company.com` / `admin123`

## Project Structure

```
attendance-system/
├── app.py                 # Main Flask application
├── requirements.txt       # Python dependencies
├── attendance.db         # SQLite database (created automatically)
├── templates/            # HTML templates
│   ├── base.html
│   ├── index.html
│   ├── login.html
│   ├── register.html
│   ├── dashboard.html
│   └── admin.html
└── static/               # Static files (CSS, JS, images)
```

## API Endpoints

### Authentication
- `POST /register` - Register new employee
- `POST /login` - Employee/Admin login

### Attendance
- `POST /checkin` - Employee check-in
- `POST /checkout` - Employee check-out
- `GET /attendance` - Get attendance records

### Admin Only
- `GET /employees` - List all employees
- `GET /generate-pdf` - Generate PDF reports
- `GET /dashboard-stats` - Get dashboard statistics

### Web Interface
- `GET /` - Home page
- `GET /login` - Login page
- `GET /dashboard` - Employee dashboard
- `GET /admin` - Admin panel

## Database Schema

### Employees Table
```sql
CREATE TABLE employees (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT UNIQUE NOT NULL,
    email TEXT UNIQUE NOT NULL,
    password_hash TEXT NOT NULL,
    role TEXT DEFAULT 'employee',
    created_at TEXT DEFAULT CURRENT_TIMESTAMP
);
```

### Attendance Table
```sql
CREATE TABLE attendance (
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
);
```

## Usage

### For Employees
1. Register or login to the system
2. Check-in at the start of your workday
3. Check-out at the end with work summary
4. View your attendance history on the dashboard

### For Administrators
1. Login with admin credentials
2. Monitor all employee attendance
3. Generate PDF reports with date/employee filters
4. Manage employee accounts

## Security Features

- JWT token-based authentication
- Password hashing with Werkzeug
- Role-based access control (Employee/Admin)
- Input validation and sanitization
- SQL injection prevention with parameterized queries

## PDF Reports

The system generates professional PDF reports with:
- Company header
- Date range filtering
- Employee-specific reports
- Formatted tables with attendance data
- Automatic timestamping

## Technologies Used

- **Backend**: Flask (Python web framework)
- **Database**: SQLite (lightweight, file-based)
- **Authentication**: JWT (JSON Web Tokens)
- **PDF Generation**: ReportLab
- **Frontend**: Bootstrap 5, jQuery, Font Awesome
- **Security**: Werkzeug (password hashing)

## Development

### Adding New Features
1. Add routes in `app.py`
2. Create corresponding HTML templates in `templates/`
3. Update JavaScript for frontend interactions
4. Test thoroughly before deployment

### Database Migrations
The system uses SQLite which doesn't require migrations. Schema changes should be handled manually or with database migration tools.

## Deployment

### Quick Start (Development)
```bash
pip install -r requirements.txt
python app.py
```
Access at: http://localhost:5000

### Production Deployment

#### Windows
1. **Install production dependencies:**
   ```bash
   pip install -r requirements-windows.txt
   ```

2. **Run production server:**
   ```bash
   waitress-serve --host=0.0.0.0 --port=8000 app:app
   ```
   Or double-click `run_prod.bat`

3. **Windows Service:**
   Use NSSM or similar tool to install as a Windows service.

#### Linux/Unix
1. **Install production dependencies:**
   ```bash
   pip install gunicorn
   ```

2. **Run with Gunicorn:**
   ```bash
   gunicorn --config gunicorn.conf.py app:app
   ```

3. **Systemd Service:**
   ```bash
   sudo cp attendance.service /etc/systemd/system/
   sudo systemctl enable attendance
   sudo systemctl start attendance
   ```

#### Docker
```bash
docker-compose up -d
```

#### IIS (Windows Server)
Configure the `web.config` file in IIS Manager.

### Environment Variables
Set these in production:
- `SECRET_KEY`: Change to a secure random key
- `FLASK_ENV`: Set to 'production'

### Security Checklist
- [ ] Change default SECRET_KEY
- [ ] Set up HTTPS/SSL certificates
- [ ] Configure firewall rules
- [ ] Set up database backups
- [ ] Use strong passwords
- [ ] Regular security updates

## Troubleshooting

### Common Issues
1. **Port already in use**: Change the port in `app.run(port=5001)`
2. **Database errors**: Delete `attendance.db` and restart (will recreate)
3. **Permission errors**: Ensure write permissions for the project directory

### Debug Mode
The app runs in debug mode by default. For production, set `debug=False`.

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## License

This project is open source and available under the MIT License.

## Support

For issues and questions:
- Check the troubleshooting section
- Review the API documentation
- Ensure all dependencies are installed correctly