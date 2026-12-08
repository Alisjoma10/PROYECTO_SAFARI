from django.core.exceptions import ValidationError
from django.db import transaction
from django.db.models import Q
from django.utils import timezone
from rest_framework import serializers
from rest_framework.decorators import api_view, authentication_classes, permission_classes
from rest_framework.authentication import SessionAuthentication
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from operaciones.models import JornadaGeneral, PuntoVenta
from operaciones.servicios_jornada import bloquear_jornada_general, fecha_local, iniciar_dia, incorporar_cajero
from productos.api import respuesta_errores
from restaurante.models import Mesa, OcupacionMesa, Pedido, OrdenPreparacion
from restaurante.servicios import datos_mesa, datos_pedido, ocupar_mesa
from usuarios.permisos import obtener_rol
from ventas.serializers import ItemSerializer
from ventas.validaciones import Entero
from ventas.servicios import asignacion_actual, datos_productos, validar_items, crear_pedido


class MesaSerializer(serializers.ModelSerializer):
    capacidad = Entero(min_value=1, max_value=100)

    class Meta:
        model = Mesa
        fields = ('identificador', 'capacidad', 'punto_venta')

    def validate(self, datos):
        punto = datos.get('punto_venta', getattr(self.instance, 'punto_venta', None))
        identificador = datos.get('identificador', getattr(self.instance, 'identificador', '')).strip().upper()
        if punto.tipo != 'RESTAURANTE':
            raise serializers.ValidationError('Las mesas pertenecen a un restaurante.')
        if Mesa.objects.filter(punto_venta=punto, identificador__iexact=identificador).exclude(pk=getattr(self.instance, 'pk', None)).exists():
            raise serializers.ValidationError('Ya existe esa mesa en el restaurante.')
        if self.instance and self.instance.estado == 'OCUPADA':
            raise serializers.ValidationError('No se puede modificar una mesa ocupada.')
        datos['identificador'] = identificador
        return datos


class RestauranteSerializer(serializers.Serializer):
    accion = serializers.ChoiceField(choices=['pedido', 'trasladar', 'liberar', 'ocupar', 'preparar', 'listo', 'entregar', 'cancelar'])
    codigo = serializers.UUIDField(required=False)
    punto_id = Entero(min_value=1, required=False)
    mesa_id = Entero(min_value=1, required=False)
    atencion_id = Entero(min_value=1, required=False, allow_null=True)
    destino_id = Entero(min_value=1, required=False)
    pedido_id = Entero(min_value=1, required=False)
    orden_id = Entero(min_value=1, required=False)
    items = ItemSerializer(many=True, required=False, default=list)
    consumo = serializers.ChoiceField(choices=['PARA_SERVIR', 'PARA_LLEVAR'], default='PARA_SERVIR')


def panel_restaurante(usuario, rol):
    if rol in ('ADMINISTRADOR', 'COCINA'):
        puntos = PuntoVenta.objects.filter(tipo='RESTAURANTE', estado=True)
        asignacion = None
    else:
        general = JornadaGeneral.objects.filter(fecha=fecha_local(), estado='ACTIVA').first()
        asignacion, _ = asignacion_actual(usuario, general)
        if asignacion.punto_venta.tipo != 'RESTAURANTE':
            raise ValidationError('Tu POS no corresponde al restaurante.')
        puntos = PuntoVenta.objects.filter(pk=asignacion.punto_venta_id)
    pedidos = Pedido.objects.filter(asignacion__punto_venta__in=puntos).exclude(estado__in=['ENTREGADO', 'CANCELADO']).order_by('fecha')
    if rol != 'COCINA':
        pedidos = Pedido.objects.filter(asignacion__punto_venta__in=puntos).exclude(estado='CANCELADO').filter(Q(estado__in=['PENDIENTE', 'EN_PREPARACION', 'LISTO']) | Q(atencion__estado='ABIERTA') | Q(venta__isnull=True)).order_by('fecha')
    if rol == 'COCINA':
        pedidos = pedidos.filter(ordenpreparacion__destino='COCINA').distinct()
    return {'puntos': [{'id': p.pk, 'nombre': p.nombre} for p in puntos],
        'mesas': [datos_mesa(m) for m in Mesa.objects.filter(punto_venta__in=puntos).select_related('punto_venta').order_by('identificador')] if rol != 'COCINA' else [],
        'pedidos': [datos_pedido(p) for p in pedidos],
        'productos': datos_productos(asignacion.punto_venta) if asignacion else []}


@transaction.atomic
def operar_restaurante(usuario, rol, datos):
    accion = datos['accion']
    general = bloquear_jornada_general()
    asignacion = None
    if rol not in ('ADMINISTRADOR', 'COCINA') or accion == 'pedido':
        asignacion, _ = asignacion_actual(usuario, general)
        if asignacion.punto_venta.tipo != 'RESTAURANTE':
            raise ValidationError('Debes estar asignado al restaurante.')
    # Las órdenes ya emitidas pueden finalizar aunque la jornada de ventas haya cerrado.
    if accion in ('pedido', 'trasladar', 'ocupar') and not general:
        raise ValidationError('No existe una jornada activa.')
    if accion == 'pedido':
        if datos.get('punto_id') != asignacion.punto_venta_id:
            raise ValidationError('El POS cambió. Actualiza el catálogo.')
        if not datos.get('codigo'):
            raise ValidationError('Falta el código de la operación.')
        previo = Pedido.objects.filter(codigo_operacion=datos['codigo']).first()
        if previo:
            if previo.asignacion.jornada.usuario_id != usuario.pk:
                raise ValidationError('Código de operación utilizado.')
            return
        items, _ = validar_items(datos['items'], asignacion.punto_venta)
        atencion = None
        if datos.get('mesa_id'):
            if datos['consumo'] != 'PARA_SERVIR':
                raise ValidationError('El pedido para llevar no utiliza mesa.')
            if 'atencion_id' in datos:
                actual = OcupacionMesa.objects.filter(mesa_id=datos['mesa_id'], fecha_fin__isnull=True).first()
                if (actual.atencion_id if actual else None) != datos['atencion_id']:
                    raise ValidationError('La atención de esta mesa cambió. Selecciona nuevamente la mesa.')
            atencion = ocupar_mesa(datos['mesa_id'], asignacion.punto_venta, usuario)
        elif rol == 'MESERO' and datos['consumo'] == 'PARA_SERVIR':
            raise ValidationError('Selecciona una mesa para el pedido.')
        crear_pedido(asignacion, items, datos['consumo'], atencion, codigo=datos['codigo'], tipo_atencion='GARZON' if rol == 'MESERO' else 'CAJA')
        return
    if accion in ('trasladar', 'liberar', 'ocupar'):
        mesa = Mesa.objects.select_for_update().filter(pk=datos.get('mesa_id'), punto_venta__tipo='RESTAURANTE', punto_venta__estado=True).first()
        if not mesa or (asignacion and mesa.punto_venta_id != asignacion.punto_venta_id):
            raise ValidationError('Mesa no disponible en tu POS.')
        if accion == 'ocupar':
            ocupar_mesa(mesa.pk, mesa.punto_venta, usuario)
            return
        ocupacion = OcupacionMesa.objects.filter(mesa=mesa, fecha_fin__isnull=True).first()
        if not ocupacion:
            raise ValidationError('La mesa no está ocupada.')
        if 'atencion_id' in datos and ocupacion.atencion_id != datos['atencion_id']:
            raise ValidationError('La atención cambió. Actualiza las mesas.')
        ahora = timezone.now()
        if accion == 'trasladar':
            destino = Mesa.objects.select_for_update().filter(pk=datos.get('destino_id'), punto_venta=mesa.punto_venta, estado='DISPONIBLE').first()
            if not destino or OcupacionMesa.objects.filter(mesa=destino, fecha_fin__isnull=True).exists():
                raise ValidationError('La mesa de destino no está disponible.')
            OcupacionMesa.objects.create(atencion=ocupacion.atencion, mesa=destino)
            destino.estado = 'OCUPADA'
            destino.save(update_fields=['estado'])
        else:
            if Pedido.objects.filter(atencion=ocupacion.atencion).exclude(estado='CANCELADO').filter(venta__isnull=True).exists() or Pedido.objects.filter(atencion=ocupacion.atencion).exclude(estado__in=['ENTREGADO', 'CANCELADO']).exists():
                raise ValidationError('Existen pedidos pendientes de pago o entrega.')
            ocupacion.atencion.estado = 'CERRADA'
            ocupacion.atencion.fecha_fin = ahora
            ocupacion.atencion.save(update_fields=['estado', 'fecha_fin'])
        ocupacion.fecha_fin = ahora
        ocupacion.save(update_fields=['fecha_fin'])
        mesa.estado = 'DISPONIBLE'
        mesa.save(update_fields=['estado'])
        return
    if accion in ('preparar', 'listo'):
        orden = OrdenPreparacion.objects.select_for_update().filter(pk=datos.get('orden_id')).select_related('pedido').first()
        if not orden or (asignacion and orden.pedido.asignacion.punto_venta_id != asignacion.punto_venta_id):
            raise ValidationError('Orden no disponible.')
        if rol == 'COCINA' and orden.destino != 'COCINA':
            raise ValidationError('Cocina no puede modificar órdenes de barra.')
        if rol == 'CAJERO' and orden.destino != 'BARRA':
            raise ValidationError('El cajero solo puede actualizar órdenes de barra.')
        if orden.pedido.estado in ('ENTREGADO', 'CANCELADO'):
            raise ValidationError('El pedido ya finalizó.')
        esperado = 'PENDIENTE' if accion == 'preparar' else 'EN_PREPARACION'
        if orden.estado != esperado:
            raise ValidationError('El estado de la orden cambió. Actualiza la pantalla.')
        orden.estado = 'EN_PREPARACION' if accion == 'preparar' else 'LISTO'
        orden.save(update_fields=['estado'])
        orden.detallepedido_set.update(estado=orden.estado)
        pedido = Pedido.objects.select_for_update().get(pk=orden.pedido_id)
        pedido.estado = 'EN_PREPARACION' if pedido.ordenpreparacion_set.exclude(estado='LISTO').exists() else 'LISTO'
        pedido.save(update_fields=['estado'])
        return
    pedido = Pedido.objects.select_for_update().filter(pk=datos.get('pedido_id')).first()
    if not pedido or (asignacion and pedido.asignacion.punto_venta_id != asignacion.punto_venta_id):
        raise ValidationError('Pedido no disponible.')
    if accion == 'entregar':
        if pedido.estado != 'LISTO':
            raise ValidationError('Todas las órdenes deben estar listas.')
        pedido.estado = 'ENTREGADO'
        pedido.fecha_entrega = timezone.now()
        pedido.detallepedido_set.update(estado='ENTREGADO')
        pedido.save(update_fields=['estado', 'fecha_entrega'])
    elif accion == 'cancelar':
        if pedido.venta_id or pedido.estado != 'PENDIENTE':
            raise ValidationError('Solo se pueden cancelar pedidos sin cobrar y sin preparar.')
        pedido.estado = 'CANCELADO'
        pedido.ordenpreparacion_set.update(estado='CANCELADO')
        pedido.detallepedido_set.update(estado='CANCELADO')
        pedido.save(update_fields=['estado'])


@api_view(['GET', 'POST'])
@authentication_classes([SessionAuthentication])
@permission_classes([IsAuthenticated])
def restaurante_api(request):
    rol = obtener_rol(request.user)
    permisos = {'ADMINISTRADOR': ['pedido', 'ocupar', 'trasladar', 'liberar', 'preparar', 'listo', 'entregar', 'cancelar'],
        'CAJERO': ['pedido', 'ocupar', 'trasladar', 'liberar', 'preparar', 'listo', 'entregar', 'cancelar'],
        'MESERO': ['pedido', 'ocupar', 'trasladar', 'liberar', 'entregar', 'cancelar'], 'COCINA': ['preparar', 'listo']}
    if rol not in permisos:
        return Response({'error': 'Acceso denegado.'}, status=403)
    if rol in ('CAJERO', 'MESERO', 'ADMINISTRADOR'):
        incorporar_cajero(request.user)
    else:
        iniciar_dia()
    try:
        if request.method == 'POST':
            serializer = RestauranteSerializer(data=request.data)
            if not serializer.is_valid():
                return respuesta_errores(serializer)
            datos = serializer.validated_data
            if datos['accion'] not in permisos[rol]:
                return Response({'error': 'No tienes permiso para esa operación.'}, status=403)
            operar_restaurante(request.user, rol, datos)
        return Response(panel_restaurante(request.user, rol))
    except ValidationError as error:
        return Response({'error': ' '.join(error.messages)}, status=400)


@api_view(['GET', 'POST', 'PATCH'])
@authentication_classes([SessionAuthentication])
@permission_classes([IsAuthenticated])
def mesas_api(request, mesa_id=None):
    if obtener_rol(request.user) != 'ADMINISTRADOR':
        return Response({'error': 'Acceso denegado.'}, status=403)
    if request.method == 'GET':
        return Response([datos_mesa(m) for m in Mesa.objects.select_related('punto_venta').order_by('identificador')])
    with transaction.atomic():
        mesa = Mesa.objects.select_for_update().filter(pk=mesa_id).first() if mesa_id else None
        if request.method == 'PATCH' and not mesa:
            return Response({'error': 'Mesa no encontrada.'}, status=404)
        if request.method == 'PATCH' and 'estado' in request.data:
            estado = request.data['estado']
            if estado not in ('DISPONIBLE', 'INACTIVA') or mesa.estado == 'OCUPADA':
                return Response({'error': 'No se puede cambiar el estado de esta mesa.'}, status=400)
            mesa.estado = estado
            mesa.save(update_fields=['estado'])
        else:
            serializer = MesaSerializer(mesa, data=request.data, partial=bool(mesa))
            if not serializer.is_valid():
                return respuesta_errores(serializer)
            mesa = serializer.save()
        return Response(datos_mesa(mesa), status=201 if request.method == 'POST' else 200)
