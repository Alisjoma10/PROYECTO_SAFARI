"""Configuración exclusiva para pruebas del navegador. Nunca utiliza MySQL."""
from tempfile import TemporaryDirectory
from pathlib import Path
from .settings_pruebas import *

_directorio_temporal = TemporaryDirectory(prefix='safari_e2e_')
DATABASES = {'default': {'ENGINE': 'django.db.backends.sqlite3',
                         'NAME': str(Path(_directorio_temporal.name) / 'aislada.sqlite3'),
                         'TEST': {'NAME': str(Path(_directorio_temporal.name) / 'test.sqlite3')}}}
ROOT_URLCONF = 'config.urls_e2e'
ALLOWED_HOSTS = ['localhost', '127.0.0.1']
