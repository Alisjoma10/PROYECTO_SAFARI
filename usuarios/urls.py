
from django.urls import path
from usuarios.views import panel_cocina
from usuarios.views import (
    iniciar_sesion,
    inicio_pos,
    cerrar_sesion,
    panel_administrador,
    panel_cajero,
    panel_mesero,
)

urlpatterns = [
    path("cocina/", panel_cocina, name="panel_cocina"),
    path('', iniciar_sesion, name='iniciar_sesion'),
    path('inicio/', inicio_pos, name='inicio_pos'),

    path('administrador/', panel_administrador, name='panel_administrador'),
    path('cajero/', panel_cajero, name='panel_cajero'),
    path('mesero/', panel_mesero, name='panel_mesero'),

    path('salir/', cerrar_sesion, name='cerrar_sesion'),
]
