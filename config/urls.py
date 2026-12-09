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

from productos.api_configuracion import configuracion_api
from productos.api_entradas import entradas_api
from ventas.api import ventas_api, consumos_api, historial_caja_api, autorizar_precio_api
from ventas.api_reportes import reportes_api
from restaurante.api import restaurante_api, mesas_api

urlpatterns = [
    path('api/configuracion/<str:grupo>/', configuracion_api),
    path('api/configuracion/<str:grupo>/<int:registro_id>/', configuracion_api),
    path('api/atracciones/<int:atraccion_id>/entradas/', entradas_api),
    path('api/atracciones/<int:atraccion_id>/entradas/<int:producto_id>/', entradas_api),
    path('api/ventas/', ventas_api),
    path('api/autorizar-precio/', autorizar_precio_api),
    path('api/consumos/', consumos_api),
    path('api/historial-caja/', historial_caja_api),
    path('api/reportes/', reportes_api),
    path('api/restaurante/', restaurante_api),
    path('api/mesas/', mesas_api),
    path('api/mesas/<int:mesa_id>/', mesas_api),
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
