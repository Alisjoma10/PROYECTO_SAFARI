from django.contrib import admin
from django.urls import path, include

from usuarios.api import sesion_api, login_api, logout_api
from productos.api import catalogo_api, producto_detalle_api
from productos.api_atracciones import(
    atracciones_api,
    atraccion_detalle_api)

from usuarios.api_personal import(
    personal_api,
    personal_detalle_api)

from operaciones.api_jornadas import jornadas_api

urlpatterns = [
    path('admin/', admin.site.urls),

    # API REST
    path('api/sesion/', sesion_api),
    path('api/login/', login_api),
    path('api/logout/', logout_api),
    path('api/productos/', catalogo_api),
    path('api/productos/<int:producto_id>/', producto_detalle_api),
    path('api/atracciones/', atracciones_api),
    path('api/atracciones/<int:atraccion_id>/', atraccion_detalle_api),
    path('api/jornadas/', jornadas_api),
    # Interfaces anteriores
    path('', include('usuarios.urls')),
    path('productos/', include('productos.urls')),
    path('api/personal/', personal_api),
    path('api/personal/<int:trabajador_id>/', personal_detalle_api),

]
