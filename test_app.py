import unittest
import json
from app import app as flask_app, init_db, DB_NAME
import tempfile
import os
import sqlite3

class AttendanceSystemTestCase(unittest.TestCase):
    def setUp(self):
        # Create a temporary database for testing
        self.db_fd, self.db_path = tempfile.mkstemp()
        flask_app.config['TESTING'] = True
        self.app = flask_app.test_client()

        # Manually set up test database
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute('''
        CREATE TABLE employees (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT UNIQUE NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            role TEXT DEFAULT 'employee',
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
        ''')

        cursor.execute('''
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
        )
        ''')

        conn.commit()
        conn.close()

        # Monkey patch the DB_NAME for this test
        self.original_db_name = DB_NAME
        import app
        app.DB_NAME = self.db_path

    def tearDown(self):
        # Restore original DB_NAME
        import app
        app.DB_NAME = self.original_db_name
        os.close(self.db_fd)
        os.unlink(self.db_path)

    def test_register_employee(self):
        """Test employee registration"""
        response = self.app.post('/register',
            data=json.dumps({
                'name': 'Test Employee',
                'email': 'test@example.com',
                'password': 'password123'
            }),
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertIn('message', data)

    def test_login_employee(self):
        """Test employee login"""
        # First register
        self.app.post('/register',
            data=json.dumps({
                'name': 'Test Employee',
                'email': 'test@example.com',
                'password': 'password123'
            }),
            content_type='application/json'
        )

        # Then login
        response = self.app.post('/login',
            data=json.dumps({
                'email': 'test@example.com',
                'password': 'password123'
            }),
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertIn('token', data)
        self.assertIn('employee', data)

    def test_checkin_without_auth(self):
        """Test checkin without authentication"""
        response = self.app.post('/checkin',
            data=json.dumps({'location': 'Office'}),
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 401)

    def test_get_attendance_without_auth(self):
        """Test getting attendance without authentication"""
        response = self.app.get('/attendance')
        self.assertEqual(response.status_code, 401)

if __name__ == '__main__':
    unittest.main()