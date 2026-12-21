from datetime import datetime
from django.contrib.auth import authenticate
from django.core import signing
from django.core.exceptions import ValidationError
from django.db import transaction, IntegrityError
from django.db.models import Q
from django.utils import timezone
from rest_framework.decorators import api_view, authentication_classes, permission_classes
from rest_framework.authentication import SessionAuthentication
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from usuarios.models import Trabajador, Usuario
from usuarios.permisos import obtener_rol
from operaciones.models import JornadaGeneral, Caja
from operaciones.servicios_jornada import fecha_local, bloquear_jornada_general, cerrar_jornadas_vencidas, hora_cierre, incorporar_cajero, ZONA_CHILE
from productos.api import respuesta_errores
from restaurante.models import Pedido, Mesa
from restaurante.servicios import ocupar_mesa, datos_mesa, datos_pedido
from ventas.models import Venta, DetalleVenta, Pago
from ventas.serializers import VentaSerializer, PagoSerializer, AutorizacionPrecioSerializer
from ventas.servicios import (asignacion_actual, datos_productos, validar_items,
                              crear_pedido, registrar_pagos, datos_venta, productos_pos)
from boleteria.models import TicketAtraccion
from uuid import uuid4
from rest_framework import serializers
from ventas.validaciones import Entero
from ventas.resumen import resumen_caja


# Una autorización corresponde al precio de un producto y a una venta concreta.
# No guardamos la contraseña del administrador en el navegador ni en la base de datos.
SAL_AUTORIZACION = 'safari.precio.especial'


def datos_autorizacion(usuario, datos):
    return {
        'usuario': usuario.pk, 'codigo': str(datos['codigo']),
        'punto': datos['punto_id'], 'producto': datos['producto_id'],
        'cantidad': datos['cantidad'], 'precio': datos['precio'],
    }


@api_view(['POST'])
@authentication_classes([SessionAuthentication])
@permission_classes([IsAuthenticated])
def autorizar_precio_api(request):
    if obtener_rol(request.user) != 'CAJERO':
        return Response({'error': 'Acceso denegado.'}, status=403)
    serializer = AutorizacionPrecioSerializer(data=request.data)
    if not serializer.is_valid():
        return respuesta_errores(serializer)
    datos = serializer.validated_data
    try:
        general = JornadaGeneral.objects.filter(fecha=fecha_local(), estado='ACTIVA').first()
        asignacion, _ = asignacion_actual(request.user, general, con_caja=True)
        if asignacion.punto_venta_id != datos['punto_id']:
            raise ValidationError('El punto de venta cambió.')
        producto = productos_pos(asignacion.punto_venta).filter(pk=datos['producto_id']).first()
        if not producto or (producto.atraccion_id and not producto.atraccion.estado):
            raise ValidationError('Producto no disponible.')
        admin = authenticate(request, username=datos['correo'].strip().lower(), password=datos['clave'])
        if not admin or obtener_rol(admin) != 'ADMINISTRADOR':
            return Response({'error': 'Credenciales administrativas incorrectas.'}, status=403)
        permiso = datos_autorizacion(request.user, datos)
        permiso['admin'] = admin.pk
        permiso['numero'] = uuid4().hex
        return Response({'autorizacion': signing.dumps(permiso, salt=SAL_AUTORIZACION), 'administrador': admin.nombre})
    except ValidationError as error:
        return Response({'error': ' '.join(error.messages)}, status=400)


def verificar_precios(usuario, datos, punto):
    usados = set()
    precios = dict(productos_pos(punto).values_list('pk', 'precio'))
    for item in datos['items']:
        precio = item.get('precio', precios.get(item['producto_id']))
        if precio == precios.get(item['producto_id']):
            continue
        token = item.get('autorizacion_precio', '')
        try:
            permiso = signing.loads(token, salt=SAL_AUTORIZACION, max_age=1800)
            esperado = datos_autorizacion(usuario, dict(item, codigo=datos['codigo'], punto_id=datos['punto_id'], precio=precio))
            if any(permiso.get(k) != v for k, v in esperado.items()) or permiso['numero'] in usados:
                raise ValueError()
            admin = Usuario.objects.filter(pk=permiso['admin'], is_active=True).first()
            if not admin or obtener_rol(admin) != 'ADMINISTRADOR':
                raise ValueError()
            usados.add(permiso['numero'])
            item['administrador_autorizador'] = admin
        except (signing.BadSignature, ValueError, KeyError, TypeError):
            raise ValidationError('El precio especial requiere autorización válida del administrador. Vuelve al pedido y autorízalo nuevamente.')


@transaction.atomic
def guardar_venta(request, datos):
    anterior = Venta.objects.filter(codigo_operacion=datos['codigo']).first()
    if anterior:
        if anterior.asignacion.jornada.usuario_id != request.user.pk:
            raise ValidationError('Código de operación utilizado.')
        return dict(datos_venta(anterior), repetida=True)
    general = bloquear_jornada_general()
    asignacion, caja = asignacion_actual(request.user, general, con_caja=True)
    if asignacion.punto_venta_id != datos['punto_id']:
        raise ValidationError('El POS cambió. Actualiza el catálogo antes de cobrar.')
    # Repetir la comprobación después de adquirir el bloqueo de jornada.
    anterior = Venta.objects.filter(codigo_operacion=datos['codigo']).first()
    if anterior:
        if anterior.asignacion.jornada.usuario_id != request.user.pk:
            raise ValidationError('Código de operación utilizado.')
        return dict(datos_venta(anterior), repetida=True)
    punto = asignacion.punto_venta
    autorizador = None
    if obtener_rol(request.user) == 'ADMINISTRADOR':
        autorizador = request.user
    pedidos = []
    atencion = None
    if datos.get('pedido_id') or datos.get('pedidos_ids') or datos.get('atencion_id'):
        if punto.tipo != 'RESTAURANTE' or datos['items'] or datos.get('mesa_id'):
            raise ValidationError('Selecciona una cuenta pendiente del restaurante sin mezclar productos.')
        if datos.get('pedido_id') and datos.get('pedidos_ids'):
            raise ValidationError('Selecciona una sola cuenta.')
        pendientes = Pedido.objects.select_for_update().filter(asignacion__punto_venta=punto, venta__isnull=True).exclude(estado='CANCELADO')
        ids = datos.get('pedidos_ids') or ([datos['pedido_id']] if datos.get('pedido_id') else [])
        if not ids or len(ids) != len(set(ids)):
            raise ValidationError('Selección de pedidos inválida.')
        pedidos = list(pendientes.filter(pk__in=ids).order_by('pk'))
        if len(pedidos) != len(ids):
            raise ValidationError('La cuenta cambió. Actualiza los pedidos antes de cobrar.')
        cuenta = pedidos[0].atencion_id
        if cuenta:
            if datos.get('atencion_id', cuenta) != cuenta or any(p.atencion_id != cuenta for p in pedidos):
                raise ValidationError('Los pedidos no pertenecen a la misma atención.')
            actuales = set(pendientes.filter(atencion_id=cuenta).values_list('pk', flat=True))
            if actuales != set(ids):
                raise ValidationError('La cuenta cambió. Actualiza los pedidos antes de cobrar.')
        elif len(pedidos) != 1 or datos.get('atencion_id'):
            raise ValidationError('Los pedidos de barra se cobran por separado.')
        items = []
        for pedido in pedidos:
            for d in pedido.detallepedido_set.select_related('producto'):
                items.append({'producto': d.producto, 'cantidad': d.cantidad, 'precio': d.precio_unitario,
                              'subtotal': d.cantidad * d.precio_unitario, 'observaciones': d.observaciones, 'autorizado_por': None})
        total = sum(item['subtotal'] for item in items)
        if not items or total > 2147483647:
            raise ValidationError('Cuenta inválida.')
    else:
        if not autorizador:
            verificar_precios(request.user, datos, punto)
        items, total = validar_items(datos['items'], punto, autorizador)
        if datos.get('mesa_id'):
            if punto.tipo != 'RESTAURANTE' or datos['consumo'] != 'PARA_SERVIR':
                raise ValidationError('Solo los pedidos para servir pueden asociarse a una mesa.')
            atencion = ocupar_mesa(datos['mesa_id'], punto, request.user)
    modalidad = datos['modalidad']
    trabajador = None
    if modalidad != 'NORMAL':
        trabajador = Trabajador.objects.filter(pk=datos.get('trabajador_id'), estado=True).first()
        if not trabajador:
            raise ValidationError('Selecciona un trabajador activo para el consumo interno.')
    elif datos.get('trabajador_id'):
        raise ValidationError('El trabajador solo corresponde a consumo interno.')
    pendiente = modalidad == 'INTERNO_MENSUAL'
    if pendiente and datos['pagos']:
        raise ValidationError('El consumo mensual no lleva un pago inmediato.')
    if timezone.now() >= hora_cierre(general.fecha):
        raise ValidationError('La jornada ha finalizado.')
    venta = Venta.objects.create(asignacion=asignacion, caja=caja, trabajador=trabajador,
        codigo_operacion=datos['codigo'], total=total, tipo_venta='INTERNA' if trabajador else 'NORMAL',
        modalidad_pago=modalidad, estado_pago='PENDIENTE' if pendiente else 'PAGADO', estado_venta='COMPLETADA')
    for item in items:
        detalle = DetalleVenta.objects.create(venta=venta, producto=item['producto'], cantidad=item['cantidad'],
            precio_unitario=item['precio'], subtotal=item['subtotal'], autorizado_por=item['autorizado_por'])
        if item['producto'].atraccion_id:
            for _ in range(item['cantidad']):
                TicketAtraccion.objects.create(atraccion=item['producto'].atraccion, detalle_venta=detalle, codigo=uuid4().hex.upper())
    vuelto = 0 if pendiente else registrar_pagos(caja, [(venta, total)], datos['pagos'], total)
    venta.vuelto = vuelto
    venta.save(update_fields=["vuelto"])
    if pedidos:
        for pedido in pedidos:
            pedido.venta = venta
            pedido.save(update_fields=['venta'])
    elif punto.tipo == 'RESTAURANTE':
        crear_pedido(asignacion, items, datos['consumo'], atencion, venta)
    return dict(datos_venta(venta), vuelto=vuelto)


@api_view(['GET', 'POST'])
@authentication_classes([SessionAuthentication])
@permission_classes([IsAuthenticated])
def ventas_api(request):
    if obtener_rol(request.user) != 'CAJERO':
        return Response({'error': 'Acceso denegado.'}, status=403)
    incorporar_cajero(request.user)
    try:
        if request.method == 'GET':
            general = JornadaGeneral.objects.filter(fecha=fecha_local(), estado='ACTIVA').first()
            asignacion, caja = asignacion_actual(request.user, general)
            punto = asignacion.punto_venta
            return Response({'punto': {'id': punto.pk, 'nombre': punto.nombre, 'tipo': punto.tipo},
                'caja': caja.pk if caja else None, 'productos': datos_productos(punto),
                'mesas': [datos_mesa(m) for m in Mesa.objects.filter(punto_venta=punto).exclude(estado='INACTIVA')],
                'pedidos': [datos_pedido(p) for p in Pedido.objects.filter(asignacion__punto_venta=punto, venta__isnull=True).exclude(estado='CANCELADO')],
                'trabajadores': [{'id': t.pk, 'nombre': t.nombre} for t in Trabajador.objects.filter(estado=True).order_by('nombre')]})
        serializer = VentaSerializer(data=request.data)
        if not serializer.is_valid():
            return respuesta_errores(serializer)
        return Response(guardar_venta(request, serializer.validated_data), status=201)
    except ValidationError as error:
        return Response({'error': ' '.join(error.messages)}, status=400)
    except IntegrityError:
        return Response({'error': 'Operación duplicada o incompatible. Consulte el historial antes de reintentar.'}, status=409)


class LiquidacionSerializer(serializers.Serializer):
    codigo = serializers.UUIDField()
    trabajador_id = Entero(min_value=1)
    mes = serializers.RegexField(r'^\d{4}-(0[1-9]|1[0-2])$')
    pagos = PagoSerializer(many=True)


@api_view(['GET', 'POST'])
@authentication_classes([SessionAuthentication])
@permission_classes([IsAuthenticated])
def consumos_api(request):
    rol = obtener_rol(request.user)
    if rol not in ('CAJERO', 'ADMINISTRADOR') or (request.method == 'POST' and rol != 'CAJERO'):
        return Response({'error': 'Acceso denegado.'}, status=403)
    pendientes = Venta.objects.filter(tipo_venta='INTERNA', estado_pago='PENDIENTE', estado_venta='COMPLETADA')
    if request.method == 'GET':
        grupos = {}
        for venta in pendientes.select_related('trabajador').order_by('fecha'):
            mes = timezone.localtime(venta.fecha).strftime('%Y-%m')
            clave = (venta.trabajador_id, mes)
            if clave not in grupos:
                grupos[clave] = {'trabajador_id': venta.trabajador_id, 'nombre': venta.trabajador.nombre, 'mes': mes, 'total': 0, 'ventas': []}
            grupos[clave]['total'] += venta.total
            grupos[clave]['ventas'].append({'id': venta.pk, 'fecha': venta.fecha, 'total': venta.total})
        return Response(list(grupos.values()))
    serializer = LiquidacionSerializer(data=request.data)
    if not serializer.is_valid():
        return respuesta_errores(serializer)
    datos = serializer.validated_data
    try:
        anio, mes = map(int, datos['mes'].split('-'))
        desde = datetime(anio, mes, 1, tzinfo=ZONA_CHILE)
        hasta = datetime(anio + (mes == 12), 1 if mes == 12 else mes + 1, 1, tzinfo=ZONA_CHILE)
    except (ValueError, OverflowError):
        return Response({'error': 'Mes inválido.'}, status=400)
    incorporar_cajero(request.user)
    try:
        with transaction.atomic():
            general = bloquear_jornada_general()
            _, caja = asignacion_actual(request.user, general, con_caja=True)
            previo = Pago.objects.filter(codigo_operacion=datos['codigo']).first()
            if previo:
                if previo.caja_id != caja.pk:
                    raise ValidationError('Código de operación utilizado.')
                return Response({'mensaje': 'Liquidación ya registrada.'})
            ventas = list(pendientes.select_for_update().filter(trabajador_id=datos['trabajador_id'], fecha__gte=desde, fecha__lt=hasta).order_by('pk'))
            if not ventas:
                raise ValidationError('No hay consumos pendientes en ese mes.')
            total = sum(v.total for v in ventas)
            vuelto = registrar_pagos(caja, [(v, v.total) for v in ventas], datos['pagos'], total, datos['codigo'])
            Venta.objects.filter(pk__in=[v.pk for v in ventas]).update(estado_pago='PAGADO')
            return Response({'mensaje': 'Consumo liquidado.', 'total': total, 'vuelto': vuelto})
    except ValidationError as error:
        return Response({'error': ' '.join(error.messages)}, status=400)
    except IntegrityError:
        return Response({'error': 'Operación duplicada.'}, status=409)


@api_view(['GET'])
@authentication_classes([SessionAuthentication])
@permission_classes([IsAuthenticated])
def historial_caja_api(request):
    rol = obtener_rol(request.user)
    if rol not in ('CAJERO', 'ADMINISTRADOR'):
        return Response({'error': 'Acceso denegado.'}, status=403)
    cerrar_jornadas_vencidas()
    cajas = Caja.objects.select_related('jornada__usuario').order_by('-fecha_apertura')
    if rol == 'CAJERO':
        cajas = cajas.filter(jornada__usuario=request.user, estado='CERRADA')
    cajas = cajas.filter(estado='CERRADA')
    return Response([dict(resumen_caja(c), id=c.pk, usuario=c.jornada.usuario.nombre,
        fecha=c.fecha_apertura, fecha_cierre=c.fecha_cierre, estado=c.estado, tipo_cierre=c.tipo_cierre,
        monto_inicial=c.monto_inicial, monto_final=c.monto_final,
        puntos=list(c.jornada.asignacionpuntoventa_set.filter(
            fecha_inicio__lte=c.fecha_cierre or timezone.now()
        ).filter(Q(fecha_fin__isnull=True) | Q(fecha_fin__gt=c.fecha_apertura)).values_list('punto_venta__nombre', flat=True).distinct())) for c in cajas[:200]])
