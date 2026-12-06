
from django.urls import path
from productos.views import lista_productos

urlpatterns = [
    path('catalogo/', lista_productos, name='lista_productos'),
]
