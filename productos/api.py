from django.db import IntegrityError, transaction
from django.db.models.deletion import ProtectedError
from django.shortcuts import get_object_or_404
from rest_framework import serializers
from rest_framework.authentication import SessionAuthentication
from rest_framework.decorators import api_view, authentication_classes, permission_classes
from rest_framework.permissions import BasePermission, IsAuthenticated
from rest_framework.response import Response

from operaciones.models import PuntoVenta
from productos.models import Atraccion, Categoria, Menu, MenuProducto, Producto
from usuarios.permisos import tiene_rol
from ventas.validaciones import Entero


class EsAdministrador(BasePermission):
    message = 'No tienes permisos para acceder.'

    def has_permission(self, request, view):
        return tiene_rol(request.user, 'ADMINISTRADOR')


class ProductoSerializer(serializers.ModelSerializer):
    menu_ids = serializers.PrimaryKeyRelatedField(
        queryset=Menu.objects.all(), many=True, write_only=True
    )
    precio = Entero(min_value=0, max_value=2147483647)
    imagen = serializers.CharField(max_length=255, allow_blank=True, required=False)

    class Meta:
        model = Producto
        fields = (
            'nombre', 'descripcion', 'precio', 'imagen', 'estado',
            'categoria', 'atraccion', 'menu_ids', 'requiere_preparacion',
        )

    def validate_imagen(self, valor):
        import re
        from django.conf import settings
        if not valor:
            return valor
        if re.fullmatch(r'/imagenes/(restaurante|atracciones|tienda)/[A-Za-z0-9_-]+\.webp', valor):
            if (settings.BASE_DIR / 'frontend/public' / valor.lstrip('/')).is_file():
                return valor
            raise serializers.ValidationError('La fotografía local no existe.')
        if valor.lower().startswith(('http://', 'https://')):
            return serializers.URLField().run_validation(valor)
        raise serializers.ValidationError('Utiliza una URL HTTP/HTTPS o una imagen local del catálogo.')

    def validate_menu_ids(self, menus):
        if len({menu.pk for menu in menus}) != len(menus):
            raise serializers.ValidationError('No repitas un menú.')
        return menus

    def validate(self, datos):
        producto = self.instance
        categoria = datos.get('categoria', getattr(producto, 'categoria', None))
        atraccion = datos.get('atraccion', getattr(producto, 'atraccion', None))
        activo = datos.get('estado', getattr(producto, 'estado', True))
        preparacion = datos.get('requiere_preparacion', getattr(producto, 'requiere_preparacion', False))
        menus = datos.get('menu_ids')
        if menus is None:
            menus = [r.menu for r in producto.menuproducto_set.all()] if producto else []
        if any(m.punto_venta.tipo != categoria.tipo for m in menus):
            raise serializers.ValidationError('Los menús deben corresponder al tipo de la categoría.')
        if (categoria.tipo == 'ATRACCIONES') != bool(atraccion):
            raise serializers.ValidationError('Las entradas requieren una atracción y los otros productos no.')
        if preparacion and categoria.tipo != 'RESTAURANTE':
            raise serializers.ValidationError('Solo los alimentos pueden requerir preparación.')
        if activo and (not categoria.estado or not any(m.estado and m.punto_venta.estado for m in menus)):
            raise serializers.ValidationError('Un producto activo necesita categoría y menú activos.')
        if activo and atraccion and not atraccion.estado:
            raise serializers.ValidationError('La atracción está deshabilitada.')
        return datos

    def sincronizar_menus(self, producto, menus):
        ids = [menu.pk for menu in menus]
        MenuProducto.objects.filter(producto=producto).exclude(
            menu_id__in=ids
        ).delete()
        for menu in menus:
            MenuProducto.objects.get_or_create(menu=menu, producto=producto)

    def create(self, validated_data):
        menus = validated_data.pop('menu_ids')
        producto = Producto.objects.create(**validated_data)
        self.sincronizar_menus(producto, menus)
        return producto

    def update(self, instance, validated_data):
        menus = validated_data.pop('menu_ids', None)
        producto = super().update(instance, validated_data)
        if menus is not None:
            self.sincronizar_menus(producto, menus)
        return producto


def consulta_productos():
    return Producto.objects.select_related(
        'categoria', 'atraccion'
    ).prefetch_related('menuproducto_set__menu__punto_venta')


def datos_producto(producto):
    puntos = {}
    menus = []
    for relacion in producto.menuproducto_set.all():
        menu = relacion.menu
        punto = menu.punto_venta
        menus.append(menu.pk)
        puntos[punto.pk] = {'id': punto.pk, 'nombre': punto.nombre}

    return {
        'id': producto.pk,
        'nombre': producto.nombre,
        'descripcion': producto.descripcion,
        'precio': producto.precio,
        'requiere_preparacion': producto.requiere_preparacion,
        'tipo': producto.categoria.tipo,
        'imagen': producto.imagen or '',
        'estado': producto.estado,
        'categoria_id': producto.categoria_id,
        'categoria': producto.categoria.nombre,
        'atraccion_id': producto.atraccion_id,
        'atraccion': producto.atraccion.nombre if producto.atraccion else None,
        'menu_ids': sorted(menus),
        'puntos_venta': list(puntos.values()),
    }


def datos_catalogo():
    categorias = Categoria.objects.order_by('nombre')
    atracciones = Atraccion.objects.filter(eliminado=False).order_by('nombre')
    puntos = PuntoVenta.objects.order_by('nombre')
    menus = Menu.objects.select_related('punto_venta').order_by(
        'punto_venta__nombre', 'nombre'
    )

    return {
        'productos': [datos_producto(p) for p in consulta_productos().filter(eliminado=False).order_by('nombre')],
        'categorias': [
            {'id': c.pk, 'nombre': c.nombre, 'estado': c.estado, 'tipo': c.tipo}
            for c in categorias
        ],
        'atracciones': [
            {'id': a.pk, 'nombre': a.nombre, 'estado': a.estado}
            for a in atracciones
        ],
        'puntos_venta': [
            {'id': p.pk, 'nombre': p.nombre, 'estado': p.estado, 'tipo': p.tipo}
            for p in puntos
        ],
        'menus': [
            {
                'id': m.pk, 'nombre': m.nombre, 'estado': m.estado,
                'punto_venta_id': m.punto_venta_id,
                'punto_venta': m.punto_venta.nombre,
                'punto_activo': m.punto_venta.estado,
                'tipo': m.punto_venta.tipo,
            }
            for m in menus
        ],
    }


def eliminar_producto_sin_historial(producto):
    # El vínculo con el menú es configuración, no historial de ventas.
    # Las demás relaciones PROTECT se respetan. El llamador debe usar
    # una transacción para restaurar los vínculos si el borrado falla.
    MenuProducto.objects.filter(producto=producto).delete()
    producto.delete()


def eliminar_o_archivar_producto(producto):
    # El savepoint restaura los vínculos con menús si PROTECT impide borrar.
    try:
        with transaction.atomic():
            eliminar_producto_sin_historial(producto)
    except ProtectedError:
        Producto.objects.filter(pk=producto.pk).update(estado=False, eliminado=True)
        return True
    return False


def respuesta_eliminacion_conflicto():
    return Response({'error': 'No se pudo completar la eliminación. Actualiza el catálogo e inténtalo de nuevo.'}, status=409)


def respuesta_errores(serializer):
    mensajes = []
    for campo, errores in serializer.errors.items():
        if isinstance(errores, list):
            mensajes.append(f"{campo}: {', '.join(map(str, errores))}")
        else:
            mensajes.append(f'{campo}: {errores}')
    return Response({'error': ' / '.join(mensajes)}, status=400)


@api_view(['GET', 'POST'])
@authentication_classes([SessionAuthentication])
@permission_classes([IsAuthenticated, EsAdministrador])
def catalogo_api(request):
    if request.method == 'GET':
        return Response(datos_catalogo())

    serializer = ProductoSerializer(data=request.data)
    if not serializer.is_valid():
        return respuesta_errores(serializer)

    if serializer.validated_data['categoria'].tipo == 'ATRACCIONES':
        return Response({'error': 'Administra las entradas desde Control de atracciones.'}, status=400)

    with transaction.atomic():
        producto = serializer.save()
        datos = datos_producto(consulta_productos().get(pk=producto.pk))
    return Response(datos, status=201)


@api_view(['PATCH', 'DELETE'])
@authentication_classes([SessionAuthentication])
@permission_classes([IsAuthenticated, EsAdministrador])
def producto_detalle_api(request, producto_id):
    try:
        with transaction.atomic():
            producto = get_object_or_404(
                Producto.objects.select_for_update(), pk=producto_id, eliminado=False
            )
            if producto.atraccion_id or producto.categoria.tipo == 'ATRACCIONES':
                return Response({'error': 'Administra las entradas desde Control de atracciones.'}, status=400)
            if request.method == 'DELETE':
                archivado = eliminar_o_archivar_producto(producto)
                return Response({'mensaje': 'Producto eliminado del catálogo. Se conservó el historial.' if archivado
                                             else 'Producto eliminado correctamente.', 'archivado': archivado})
            serializer = ProductoSerializer(producto, data=request.data, partial=True)
            if not serializer.is_valid():
                return respuesta_errores(serializer)
            if serializer.validated_data.get('categoria', producto.categoria).tipo == 'ATRACCIONES':
                return Response({'error': 'Administra las entradas desde Control de atracciones.'}, status=400)
            producto = serializer.save()
            datos = datos_producto(consulta_productos().get(pk=producto.pk))
    except IntegrityError:
        if request.method == 'DELETE':
            return respuesta_eliminacion_conflicto()
        raise
    return Response(datos)
