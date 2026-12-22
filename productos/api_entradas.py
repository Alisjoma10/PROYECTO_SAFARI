from django.db import IntegrityError, transaction
from django.shortcuts import get_object_or_404
from rest_framework.decorators import api_view, authentication_classes, permission_classes
from rest_framework.authentication import SessionAuthentication
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from productos.api import (EsAdministrador, ProductoSerializer, respuesta_errores,
    eliminar_o_archivar_producto, respuesta_eliminacion_conflicto)
from productos.api_atracciones import datos_atraccion
from productos.models import Atraccion, Categoria, Producto


@api_view(['POST', 'PATCH', 'DELETE'])
@authentication_classes([SessionAuthentication])
@permission_classes([IsAuthenticated, EsAdministrador])
def entradas_api(request, atraccion_id, producto_id=None):
    with transaction.atomic():
        atraccion = get_object_or_404(Atraccion.objects.select_for_update(), pk=atraccion_id, eliminado=False)
        producto = get_object_or_404(Producto.objects.select_for_update(), pk=producto_id, atraccion=atraccion, eliminado=False) if producto_id else None
        if (request.method in ('PATCH', 'DELETE')) != bool(producto):
            return Response({'error': 'Ruta incorrecta.'}, status=400)
        if request.method == 'DELETE':
            # El producto de menor identificador es la entrada general.
            # No promover automáticamente una tarifa diferenciada.
            vigentes = atraccion.producto_set.filter(eliminado=False)
            if (vigentes.order_by('pk').values_list('pk', flat=True).first() == producto.pk
                    and vigentes.exclude(pk=producto.pk).exists()):
                return Response({
                    'error': 'No puedes eliminar la entrada general mientras existan tarifas diferenciadas. '
                             'Elimina primero esas tarifas o desactiva la entrada general.'
                }, status=409)
            try:
                with transaction.atomic():
                    archivado = eliminar_o_archivar_producto(producto)
            except IntegrityError:
                return respuesta_eliminacion_conflicto()
            return Response(dict(datos_atraccion(atraccion), archivado=archivado))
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
