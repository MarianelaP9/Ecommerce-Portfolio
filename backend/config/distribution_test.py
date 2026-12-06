"""Fast isolated tests: SQLite only; never proof of PostgreSQL or MongoDB compatibility."""
import os, secrets
os.environ['DEBUG'] = '1'
os.environ['SECRET_KEY'] = secrets.token_urlsafe(64)
from .settings import *
DATABASES = {'default': {'ENGINE': 'django.db.backends.sqlite3', 'NAME': ':memory:'}}
EMAIL_BACKEND = 'django.core.mail.backends.locmem.EmailBackend'
STORE_MAIL_EXTERNAL_ENABLED = False
MONGO_HOST = '127.0.0.1'
MONGO_PORT = 55999
MONGO_URI = 'mongodb://127.0.0.1:55999/?directConnection=true'
MONGO_DB_NAME = 'test_distribution_disposable'
MEDIA_ROOT = BASE_DIR / '.pytest_cache' / 'distribution-media'

# Unit schema only: PostgreSQL-specific migrations are tested separately with real PostgreSQL.
MIGRATION_MODULES = {name: None for name in ('auth','contenttypes','sessions','admin','authtoken','core','authentication','catalog','landing','visual_config','shipping','instagram')}
