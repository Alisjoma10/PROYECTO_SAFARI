"""
URL configuration for config project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""


from django.contrib import admin
from django.urls import path, include

from usuarios.api import sesion_api, login_api, logout_api
from productos.api import catalogo_api


urlpatterns = [

    path('admin/', admin.site.urls),

    # API REST
    path('api/sesion/', sesion_api),
    path('api/login/', login_api),
    path('api/logout/', logout_api),
    path('api/productos/', catalogo_api),

    # Interfaces anteriores
    path('', include('usuarios.urls')),
    path('productos/', include('productos.urls')),
]
