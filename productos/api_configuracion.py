from django.db import transaction, IntegrityError
from django.shortcuts import get_object_or_404
from rest_framework import serializers
from rest_framework.decorators import api_view, authentication_classes, permission_classes
from rest_framework.authentication import SessionAuthentication
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from operaciones.models import PuntoVenta, AsignacionPuntoVenta
from productos.models import Categoria, Menu
from productos.api import EsAdministrador, respuesta_errores
from restaurante.models import Mesa


class PuntoSerializer(serializers.ModelSerializer):
    class Meta:
        model = PuntoVenta
        fields = ('nombre', 'tipo', 'estado')

    def validate(self, datos):
        if self.instance:
            if datos.get('tipo', self.instance.tipo) != self.instance.tipo:
                raise serializers.ValidationError('No se puede cambiar el tipo de un POS existente.')
            if datos.get('estado') is False and AsignacionPuntoVenta.objects.filter(punto_venta=self.instance, estado='ACTIVA').exists():
                raise serializers.ValidationError('Hay trabajadores asignados a este POS.')
            if datos.get('estado') is False and Mesa.objects.filter(punto_venta=self.instance, estado='OCUPADA').exists():
                raise serializers.ValidationError('Hay mesas ocupadas en este POS.')
        return datos


class CategoriaSerializer(serializers.ModelSerializer):
    class Meta:
        model = Categoria
        fields = ('nombre', 'descripcion', 'tipo', 'estado')

    def validate(self, datos):
        nombre = datos.get('nombre', getattr(self.instance, 'nombre', ''))
        tipo = datos.get('tipo', getattr(self.instance, 'tipo', ''))
        if Categoria.objects.filter(nombre__iexact=nombre, tipo=tipo).exclude(pk=getattr(self.instance, 'pk', None)).exists():
            raise serializers.ValidationError('Ya existe esa categoría para este tipo de POS.')
        if self.instance and tipo != self.instance.tipo and self.instance.producto_set.exists():
            raise serializers.ValidationError('La categoría tiene productos asociados.')
        return datos


class MenuSerializer(serializers.ModelSerializer):
    class Meta:
        model = Menu
        fields = ('nombre', 'descripcion', 'punto_venta', 'estado')

    def validate(self, datos):
        punto = datos.get('punto_venta', getattr(self.instance, 'punto_venta', None))
        nombre = datos.get('nombre', getattr(self.instance, 'nombre', ''))
        if Menu.objects.filter(nombre__iexact=nombre, punto_venta=punto).exclude(pk=getattr(self.instance, 'pk', None)).exists():
            raise serializers.ValidationError('Ya existe ese menú en el POS.')
        if self.instance and punto != self.instance.punto_venta and self.instance.menuproducto_set.exists():
            raise serializers.ValidationError('El menú tiene productos asociados. Cree otro menú para el nuevo POS.')
        return datos


@api_view(['GET', 'POST', 'PATCH'])
@authentication_classes([SessionAuthentication])
@permission_classes([IsAuthenticated, EsAdministrador])
def configuracion_api(request, grupo, registro_id=None):
    opciones = {'pos': (PuntoVenta, PuntoSerializer), 'categorias': (Categoria, CategoriaSerializer), 'menus': (Menu, MenuSerializer)}
    if grupo not in opciones:
        return Response({'error': 'Configuración no disponible.'}, status=404)
    modelo, clase = opciones[grupo]
    if request.method == 'GET':
        return Response([dict(clase(objeto).data, id=objeto.pk) for objeto in modelo.objects.all().order_by('nombre')])
    if (request.method == 'PATCH') != (registro_id is not None):
        return Response({'error': 'Ruta incorrecta.'}, status=400)
    try:
        with transaction.atomic():
            objeto = get_object_or_404(modelo.objects.select_for_update(), pk=registro_id) if registro_id else None
            serializer = clase(objeto, data=request.data, partial=objeto is not None)
            if not serializer.is_valid():
                return respuesta_errores(serializer)
            objeto = serializer.save()
            return Response(dict(clase(objeto).data, id=objeto.pk), status=200 if registro_id else 201)
    except IntegrityError:
        return Response({'error': 'Registro duplicado o incompatible.'}, status=409)
