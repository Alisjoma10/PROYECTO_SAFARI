"""Sirve el React compilado y la API real en el mismo servidor de pruebas."""
from pathlib import Path
from django.http import FileResponse
from django.urls import path, re_path
from django.views.static import serve
from .urls import urlpatterns as api_urls

DIST = Path(__file__).resolve().parent.parent / 'frontend' / 'dist'


def inicio(request):
    return FileResponse((DIST / 'index.html').open('rb'), content_type='text/html')


urlpatterns = [path('', inicio),
               re_path(r'^(?P<path>(?:assets|safari|imagenes)/.+)$', serve,
                       {'document_root': str(DIST)})] + api_urls
