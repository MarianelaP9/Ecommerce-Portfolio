"""Disposable integration-test configuration; never a production settings module."""
import os
from .settings import *
DEBUG = True
DATABASES['default']['TEST'] = {'NAME': 'test_instagram_qa_' + (os.getenv('INSTALLATION_ID') or 'ci_ecommerce')}
STOREFRONT_PUBLIC_URL = 'http://localhost:5173'
COMMERCIAL_CONSENT_FRONTEND_ORIGIN = STOREFRONT_PUBLIC_URL
STORE_MAIL_TRANSPORT = 'auto'
EMAIL_BACKEND = 'django.core.mail.backends.locmem.EmailBackend'
EMAIL_HOST_USER = EMAIL_HOST_PASSWORD = ''
STORE_MAIL_EXTERNAL_ENABLED = False
MONGO_DB_NAME = 'test_' + (os.getenv('INSTALLATION_ID') or 'ci_ecommerce')
MEDIA_ROOT = BASE_DIR / '.pytest_cache' / 'integration-media'

CORS_ALLOWED_ORIGINS = [STOREFRONT_PUBLIC_URL]
CSRF_TRUSTED_ORIGINS = CORS_ALLOWED_ORIGINS
MEDIA_ROOT.mkdir(parents=True, exist_ok=True)
