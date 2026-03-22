#!/usr/bin/env python3
"""
Windows deployment script for Attendance Management System
Run with: python deploy_windows.py
"""

import os
import sys
import subprocess
import shutil

def create_windows_service():
    """Create Windows service configuration"""
    service_content = '''
# Windows Service Configuration
# To install as a service, you can use tools like:
# - NSSM (Non-Sucking Service Manager)
# - Windows Service Wrapper
# - pywin32

# Example NSSM command:
# nssm install AttendanceSystem "C:\\Path\\To\\venv\\Scripts\\python.exe" "C:\\Path\\To\\app.py"
# nssm set AttendanceSystem AppDirectory "C:\\Path\\To\\Your\\App"
# nssm start AttendanceSystem
'''
    with open('windows_service.txt', 'w') as f:
        f.write(service_content.strip())
    print("✓ Created windows_service.txt")

def create_bat_files():
    """Create Windows batch files for easy running"""

    # Development run script
    dev_script = '''@echo off
echo Starting Attendance Management System (Development)...
cd /d "%~dp0"
if exist .venv\\Scripts\\activate.bat (
    call .venv\\Scripts\\activate.bat
)
python app.py
pause
'''
    with open('run_dev.bat', 'w') as f:
        f.write(dev_script)
    print("✓ Created run_dev.bat")

    # Production run script (using Waitress for Windows)
    prod_script = '''@echo off
echo Starting Attendance Management System (Production)...
cd /d "%~dp0"
if exist .venv\\Scripts\\activate.bat (
    call .venv\\Scripts\\activate.bat
)
waitress-serve --host=0.0.0.0 --port=8000 app:app
pause
'''
    with open('run_prod.bat', 'w') as f:
        f.write(prod_script)
    print("✓ Created run_prod.bat")

def update_requirements():
    """Update requirements.txt with Windows-compatible packages"""
    windows_requirements = '''
Flask==2.3.3
reportlab==4.0.7
PyJWT==2.8.0
Werkzeug==2.3.7
waitress==2.1.2
'''
    with open('requirements-windows.txt', 'w') as f:
        f.write(windows_requirements.strip())
    print("✓ Created requirements-windows.txt")

def create_iis_config():
    """Create IIS configuration for Windows Server deployment"""
    iis_config = '''
<?xml version="1.0" encoding="UTF-8"?>
<configuration>
    <system.webServer>
        <handlers>
            <add name="PythonHandler"
                 path="*"
                 verb="*"
                 modules="FastCgiModule"
                 scriptProcessor="C:\\Python39\\python.exe|C:\\Path\\To\\Your\\App\\wfastcgi.py"
                 resourceType="Unspecified" />
        </handlers>
        <fastCgi>
            <application fullPath="C:\\Python39\\python.exe"
                        arguments="C:\\Path\\To\\Your\\App\\wfastcgi.py">
                <environmentVariables>
                    <environmentVariable name="PYTHONPATH" value="C:\\Path\\To\\Your\\App" />
                    <environmentVariable name="WSGI_HANDLER" value="app.app" />
                </environmentVariables>
            </application>
        </fastCgi>
    </system.webServer>
</configuration>
'''
    with open('web.config', 'w') as f:
        f.write(iis_config.strip())
    print("✓ Created web.config (IIS)")

def main():
    print("🚀 Setting up Windows deployment for Attendance Management System")
    print("=" * 60)

    print("Creating Windows-specific deployment files...")

    create_windows_service()
    create_bat_files()
    update_requirements()
    create_iis_config()

    print("\n" + "=" * 60)
    print("✅ Windows deployment setup complete!")
    print("\n📋 Windows deployment options:")
    print("1. Development: Double-click run_dev.bat")
    print("2. Production: Install waitress, then run_prod.bat")
    print("3. IIS: Configure web.config in IIS Manager")
    print("4. Service: Use NSSM or similar tool with windows_service.txt")
    print("\n🔒 Security reminders:")
    print("- Change SECRET_KEY in app.py")
    print("- Set up proper database backups")
    print("- Configure Windows Firewall")
    print("- Use HTTPS in production")

if __name__ == "__main__":
    main()
