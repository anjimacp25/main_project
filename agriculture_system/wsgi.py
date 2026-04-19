"""
WSGI config for agriculture_system project.
"""

import os

from django.core.wsgi import get_wsgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'agriculture_system.settings')

application = get_wsgi_application()
