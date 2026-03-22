#!/usr/bin/env python3
"""
Production deployment script for Attendance Management System
Run with: python deploy.py
"""

import os
import sys
import subprocess
import shutil

def check_requirements():
    """Check if required packages are installed"""
    try:
        import gunicorn
        import flask
        import reportlab
        import jwt
        print("✓ All required packages are installed")
        return True
    except ImportError as e:
        print(f"✗ Missing package: {e}")
        return False

def create_production_config():
    """Create production configuration"""
    config_content = '''
import os

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'change-this-in-production-really'
    DEBUG = False
    TESTING = False

class DevelopmentConfig(Config):
    DEBUG = True

class ProductionConfig(Config):
    DEBUG = False
    SECRET_KEY = os.environ.get('SECRET_KEY')

config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'default': DevelopmentConfig
}
'''
    with open('config.py', 'w') as f:
        f.write(config_content.strip())
    print("✓ Created config.py")

def create_gunicorn_config():
    """Create Gunicorn configuration for production"""
    gunicorn_config = '''
# Gunicorn configuration file
bind = "0.0.0.0:8000"
workers = 3
worker_class = "sync"
worker_connections = 1000
timeout = 30
keepalive = 2
max_requests = 1000
max_requests_jitter = 50
user = "www-data"
group = "www-data"
tmp_upload_dir = None
'''
    with open('gunicorn.conf.py', 'w') as f:
        f.write(gunicorn_config.strip())
    print("✓ Created gunicorn.conf.py")

def create_systemd_service():
    """Create systemd service file for Linux deployment"""
    service_content = '''
[Unit]
Description=Attendance Management System
After=network.target

[Service]
User=www-data
Group=www-data
WorkingDirectory=/path/to/your/app
Environment="PATH=/path/to/your/venv/bin"
ExecStart=/path/to/your/venv/bin/gunicorn --config gunicorn.conf.py app:app
Restart=always

[Install]
WantedBy=multi-user.target
'''
    with open('attendance.service', 'w') as f:
        f.write(service_content.strip())
    print("✓ Created attendance.service (systemd)")

def create_dockerfile():
    """Create Dockerfile for containerized deployment"""
    dockerfile_content = '''
FROM python:3.9-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \\
    gcc \\
    && rm -rf /var/lib/apt/lists/*

# Copy requirements and install Python packages
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
RUN pip install gunicorn

# Copy application code
COPY . .

# Create non-root user
RUN useradd --create-home --shell /bin/bash app \\
    && chown -R app:app /app
USER app

EXPOSE 8000

HEALTHCHECK --interval=30s --timeout=30s --start-period=5s --retries=3 \\
    CMD curl -f http://localhost:8000/ || exit 1

CMD ["gunicorn", "--bind", "0.0.0.0:8000", "--workers", "3", "app:app"]
'''
    with open('Dockerfile', 'w') as f:
        f.write(dockerfile_content.strip())
    print("✓ Created Dockerfile")

def create_docker_compose():
    """Create docker-compose.yml for easy deployment"""
    compose_content = '''
version: '3.8'

services:
  attendance-app:
    build: .
    ports:
      - "8000:8000"
    environment:
      - SECRET_KEY=your-super-secret-key-change-this
    volumes:
      - ./attendance.db:/app/attendance.db
    restart: unless-stopped
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:8000"]
      interval: 30s
      timeout: 10s
      retries: 3

  nginx:
    image: nginx:alpine
    ports:
      - "80:80"
    volumes:
      - ./nginx.conf:/etc/nginx/nginx.conf:ro
    depends_on:
      - attendance-app
    restart: unless-stopped
'''
    with open('docker-compose.yml', 'w') as f:
        f.write(compose_content.strip())
    print("✓ Created docker-compose.yml")

def create_nginx_config():
    """Create Nginx configuration for reverse proxy"""
    nginx_config = '''
events {
    worker_connections 1024;
}

http {
    upstream attendance_app {
        server attendance-app:8000;
    }

    server {
        listen 80;
        server_name localhost;

        location / {
            proxy_pass http://attendance_app;
            proxy_set_header Host $host;
            proxy_set_header X-Real-IP $remote_addr;
            proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
            proxy_set_header X-Forwarded-Proto $scheme;
        }

        location /static {
            alias /app/static;
            expires 1y;
            add_header Cache-Control "public, immutable";
        }
    }
}
'''
    with open('nginx.conf', 'w') as f:
        f.write(nginx_config.strip())
    print("✓ Created nginx.conf")

def main():
    print("🚀 Setting up production deployment for Attendance Management System")
    print("=" * 60)

    if not check_requirements():
        print("Installing missing packages...")
        subprocess.run([sys.executable, "-m", "pip", "install", "gunicorn", "curl"])

    print("\nCreating deployment files...")

    create_production_config()
    create_gunicorn_config()
    create_systemd_service()
    create_dockerfile()
    create_docker_compose()
    create_nginx_config()

    print("\n" + "=" * 60)
    print("✅ Deployment setup complete!")
    print("\n📋 Next steps:")
    print("1. For local production: gunicorn --config gunicorn.conf.py app:app")
    print("2. For Docker: docker-compose up -d")
    print("3. For systemd: sudo cp attendance.service /etc/systemd/system/ && sudo systemctl enable attendance")
    print("\n🔒 Security reminders:")
    print("- Change SECRET_KEY in config.py")
    print("- Set up proper database backups")
    print("- Configure firewall rules")
    print("- Use HTTPS in production")

if __name__ == "__main__":
    main()
