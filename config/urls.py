from django.contrib import admin
from django.urls import path, include

from usuarios.api import sesion_api, login_api, logout_api
from productos.api import catalogo_api, producto_detalle_api
from productos.api_atracciones import (
    atracciones_api,
    atraccion_detalle_api
)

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
    # Interfaces anteriores
    path('', include('usuarios.urls')),
    path('productos/', include('productos.urls')),
]
