from rest_framework.decorators import (
    api_view,
    authentication_classes,
    permission_classes
)
from rest_framework.authentication import SessionAuthentication
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from productos.models import Producto, Categoria
from operaciones.models import PuntoVenta
from usuarios.permisos import tiene_rol


@api_view(['GET'])
@authentication_classes([SessionAuthentication])
@permission_classes([IsAuthenticated])
def catalogo_api(request):

    if not tiene_rol(request.user, 'ADMINISTRADOR'):
        return Response({
            'error': 'No tienes permisos para acceder.'
        }, status=403)

    productos = Producto.objects.filter(
        estado=True
    ).select_related(
        'categoria'
    ).prefetch_related(
        'menuproducto_set__menu__punto_venta'
    ).order_by('nombre')

    datos_productos = []

    for producto in productos:

        puntos = {}

        for relacion in producto.menuproducto_set.all():

            punto = relacion.menu.punto_venta

            if punto.estado and relacion.menu.estado:
                puntos[punto.pk] = {
                    'id': punto.pk,
                    'nombre': punto.nombre,
                }

        datos_productos.append({
            'id': producto.pk,
            'nombre': producto.nombre,
            'descripcion': producto.descripcion,
            'precio': producto.precio,
            'imagen': str(producto.imagen or ''),
            'categoria_id': producto.categoria_id,
            'categoria': producto.categoria.nombre,
            'puntos_venta': list(puntos.values()),
        })

    categorias = Categoria.objects.filter(
        estado=True
    ).order_by('nombre')

    puntos_venta = PuntoVenta.objects.filter(
        estado=True
    ).order_by('nombre')

    return Response({
        'productos': datos_productos,
        'categorias': [
            {
                'id': categoria.pk,
                'nombre': categoria.nombre,
            }
            for categoria in categorias
        ],
        'puntos_venta': [
            {
                'id': punto.pk,
                'nombre': punto.nombre,
            }
            for punto in puntos_venta
        ],
    })