from django.db import transaction
from django.shortcuts import get_object_or_404
from rest_framework.decorators import api_view, authentication_classes, permission_classes
from rest_framework.authentication import SessionAuthentication
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from productos.api import EsAdministrador, ProductoSerializer, respuesta_errores
from productos.api_atracciones import datos_atraccion
from productos.models import Atraccion, Categoria, Producto


@api_view(['POST', 'PATCH'])
@authentication_classes([SessionAuthentication])
@permission_classes([IsAuthenticated, EsAdministrador])
def entradas_api(request, atraccion_id, producto_id=None):
    with transaction.atomic():
        atraccion = get_object_or_404(Atraccion.objects.select_for_update(), pk=atraccion_id)
        producto = get_object_or_404(Producto, pk=producto_id, atraccion=atraccion) if producto_id else None
        if (request.method == 'PATCH') != bool(producto):
            return Response({'error': 'Ruta incorrecta.'}, status=400)
        categoria, _ = Categoria.objects.get_or_create(nombre='Entradas y tickets', tipo='ATRACCIONES', defaults={'descripcion': 'Entradas para las atracciones del parque.', 'estado': True})
        if not isinstance(request.data, dict):
            return Response({"error": "Datos incorrectos."}, status=400)
        datos = dict(request.data)
        datos.update(categoria=categoria.pk, atraccion=atraccion.pk, requiere_preparacion=False)
        serializer = ProductoSerializer(producto, data=datos, partial=bool(producto))
        if not serializer.is_valid():
            return respuesta_errores(serializer)
        serializer.save()
        return Response(datos_atraccion(atraccion), status=200 if producto else 201)
