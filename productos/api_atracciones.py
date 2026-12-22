from django.db import IntegrityError, transaction
from django.db.models.deletion import ProtectedError
from django.shortcuts import get_object_or_404

from rest_framework import serializers
from rest_framework.authentication import SessionAuthentication
from rest_framework.decorators import (
    api_view,
    authentication_classes,
    permission_classes
)
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from productos.models import Atraccion
from productos.api import (EsAdministrador, respuesta_errores,
    eliminar_producto_sin_historial, respuesta_eliminacion_conflicto)


class AtraccionSerializer(serializers.ModelSerializer):

    class Meta:
        model = Atraccion
        fields = (
            'nombre',
            'descripcion',
            'estado',
        )

    def validate_nombre(self, valor):

        valor = valor.strip()

        if not valor:
            raise serializers.ValidationError(
                'El nombre es obligatorio.'
            )

        existentes = Atraccion.objects.filter(
            nombre__iexact=valor, eliminado=False
        )

        if self.instance:
            existentes = existentes.exclude(
                pk=self.instance.pk
            )

        if existentes.exists():
            raise serializers.ValidationError(
                'Ya existe una atracción con este nombre.'
            )

        return valor


def datos_atraccion(atraccion):

    return {
        'id': atraccion.pk,
        'nombre': atraccion.nombre,
        'descripcion': atraccion.descripcion,
        'estado': atraccion.estado,
        'productos': [
            {
                'id': producto.pk,
                'nombre': producto.nombre,
                'precio': producto.precio,
                'descripcion': producto.descripcion,
                'imagen': producto.imagen,
                'menu_ids': list(producto.menuproducto_set.values_list('menu_id', flat=True)),
                'estado': producto.estado,
            }
            for producto in atraccion.producto_set.filter(eliminado=False)
        ],
    }


@api_view(['GET', 'POST'])
@authentication_classes([SessionAuthentication])
@permission_classes([IsAuthenticated, EsAdministrador])
def atracciones_api(request):

    if request.method == 'GET':

        atracciones = Atraccion.objects.filter(eliminado=False).prefetch_related(
            'producto_set'
        ).order_by('nombre')

        return Response([
            datos_atraccion(atraccion)
            for atraccion in atracciones
        ])

    serializer = AtraccionSerializer(data=request.data)

    if not serializer.is_valid():
        return respuesta_errores(serializer)

    atraccion = serializer.save()

    return Response(
        datos_atraccion(atraccion),
        status=201
    )


@api_view(['PATCH', 'DELETE'])
@authentication_classes([SessionAuthentication])
@permission_classes([IsAuthenticated, EsAdministrador])
def atraccion_detalle_api(request, atraccion_id):
    try:
        with transaction.atomic():
            atraccion = get_object_or_404(
                Atraccion.objects.select_for_update(), pk=atraccion_id, eliminado=False
            )
            if request.method == 'DELETE':
                # Si alguna tarifa tiene historial, se revierte todo el borrado
                # y se archiva la atracción completa junto con sus tarifas.
                try:
                    with transaction.atomic():
                        for producto in atraccion.producto_set.select_for_update().order_by('pk'):
                            eliminar_producto_sin_historial(producto)
                        atraccion.delete()
                except ProtectedError:
                    Atraccion.objects.filter(pk=atraccion_id).update(estado=False, eliminado=True)
                    atraccion.producto_set.update(estado=False, eliminado=True)
                    return Response({'archivado': True, 'mensaje': 'Atracción eliminada del catálogo. Se conservó el historial.'})
                return Response({'archivado': False, 'mensaje': 'Atracción y sus entradas eliminadas correctamente.'})
            serializer = AtraccionSerializer(
                atraccion, data=request.data, partial=True
            )
            if not serializer.is_valid():
                return respuesta_errores(serializer)
            atraccion = serializer.save()
            return Response(datos_atraccion(atraccion))
    except IntegrityError:
        if request.method == 'DELETE':
            return respuesta_eliminacion_conflicto()
        raise
