import os
import sys


# Replace YOUR_USERNAME with your PythonAnywhere username.
project_home = '/home/YOUR_USERNAME/Med'

if project_home not in sys.path:
    sys.path.insert(0, project_home)

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'Med.settings')
os.environ.setdefault('DJANGO_SECRET_KEY', 'change-this-secret-key-before-hosting')
os.environ.setdefault('DJANGO_DEBUG', 'False')
os.environ.setdefault('DJANGO_ALLOWED_HOSTS', 'YOUR_USERNAME.pythonanywhere.com')
os.environ.setdefault(
    'DJANGO_CSRF_TRUSTED_ORIGINS',
    'https://YOUR_USERNAME.pythonanywhere.com',
)
os.environ.setdefault('DJANGO_SECURE_SSL_REDIRECT', 'True')
os.environ.setdefault('DJANGO_SESSION_COOKIE_SECURE', 'True')
os.environ.setdefault('DJANGO_CSRF_COOKIE_SECURE', 'True')
os.environ.setdefault('DJANGO_SECURE_HSTS_SECONDS', '0')

from django.core.wsgi import get_wsgi_application

application = get_wsgi_application()
