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
from productos.api import EsAdministrador, respuesta_errores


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
            nombre__iexact=valor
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
            for producto in atraccion.producto_set.all()
        ],
    }


@api_view(['GET', 'POST'])
@authentication_classes([SessionAuthentication])
@permission_classes([IsAuthenticated, EsAdministrador])
def atracciones_api(request):

    if request.method == 'GET':

        atracciones = Atraccion.objects.prefetch_related(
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


@api_view(['PATCH'])
@authentication_classes([SessionAuthentication])
@permission_classes([IsAuthenticated, EsAdministrador])
def atraccion_detalle_api(request, atraccion_id):

    atraccion = get_object_or_404(
        Atraccion,
        pk=atraccion_id
    )

    serializer = AtraccionSerializer(
        atraccion,
        data=request.data,
        partial=True
    )

    if not serializer.is_valid():
        return respuesta_errores(serializer)

    atraccion = serializer.save()

    return Response(datos_atraccion(atraccion))