"""Modo local opcional sin MySQL, con una base persistente y hash de producción."""
import os
for clave in ("DB_NAME", "DB_USER", "DB_PASSWORD", "DB_HOST", "DB_PORT"):
    os.environ.setdefault(clave, "local")
from .settings import *

DATABASES = {'default': {'ENGINE': 'django.db.backends.sqlite3',
                         'NAME': BASE_DIR / 'db.sqlite3'}}
