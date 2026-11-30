from django.urls import path
from usuarios.views import iniciar_sesion, inicio_pos, cerrar_sesion

urlpatterns = [
    path('', iniciar_sesion, name='iniciar_sesion'),
    path('inicio/', inicio_pos, name='inicio_pos'),
    path('salir/', cerrar_sesion, name='cerrar_sesion'),
]
