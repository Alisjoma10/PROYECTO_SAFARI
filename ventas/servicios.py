from django.core.exceptions import ValidationError

from operaciones.models import AsignacionPuntoVenta, Caja, MovimientoCaja
from productos.models import Producto, MenuProducto
from ventas.models import Venta, DetalleVenta, Pago, AplicacionPago
from restaurante.models import Pedido, DetallePedido, OrdenPreparacion
from boleteria.models import TicketAtraccion

MAXIMO = 2147483647


def asignacion_actual(usuario, general, con_caja=False):
    if not general:
        raise ValidationError('No existe una jornada activa.')
    asignacion = AsignacionPuntoVenta.objects.filter(
        jornada__usuario=usuario, jornada__jornada_general=general,
        jornada__estado='ACTIVA', estado='ACTIVA', punto_venta__estado=True
    ).select_related('punto_venta', 'jornada').first()
    if not asignacion:
        raise ValidationError('No tienes un punto de venta asignado.')
    caja = Caja.objects.filter(jornada=asignacion.jornada, estado='ABIERTA').first()
    if con_caja and not caja:
        raise ValidationError('Debes abrir tu caja antes de vender.')
    return asignacion, caja


def productos_pos(punto):
    return Producto.objects.filter(
        estado=True, categoria__estado=True, categoria__tipo=punto.tipo,
        menuproducto__menu__punto_venta=punto, menuproducto__menu__estado=True,
        menuproducto__menu__punto_venta__estado=True
    ).select_related('categoria', 'atraccion').distinct().order_by('nombre')


def datos_productos(punto):
    productos = []
    for producto in productos_pos(punto):
        if producto.atraccion_id and not producto.atraccion.estado:
            continue
        if (punto.tipo == 'ATRACCIONES') != bool(producto.atraccion_id):
            continue
        productos.append({
            'id': producto.pk, 'nombre': producto.nombre, 'precio': producto.precio,
            'imagen': producto.imagen, 'categoria': producto.categoria.nombre,
            'menus': list(MenuProducto.objects.filter(producto=producto, menu__punto_venta=punto, menu__estado=True).values_list('menu__nombre', flat=True)),
            'requiere_preparacion': producto.requiere_preparacion,
        })
    return productos


def validar_items(items, punto, autorizador=None):
    disponibles = {p.pk: p for p in productos_pos(punto)}
    resultado = []
    total = 0
    if not items or len(items) > 100:
        raise ValidationError('Debes seleccionar entre 1 y 100 líneas de productos.')
    for item in items:
        producto = disponibles.get(item['producto_id'])
        if not producto or (producto.atraccion_id and not producto.atraccion.estado):
            raise ValidationError('Hay productos que no están disponibles en este POS.')
        if (punto.tipo == 'ATRACCIONES') != bool(producto.atraccion_id):
            raise ValidationError('El producto no corresponde al tipo de POS.')
        precio = item.get('precio', producto.precio)
        permiso = item.get('administrador_autorizador', autorizador)
        if precio != producto.precio and not permiso:
            raise ValidationError('El precio especial requiere autorización del administrador.')
        subtotal = precio * item['cantidad']
        total += subtotal
        if total > MAXIMO:
            raise ValidationError('El total supera el máximo permitido.')
        resultado.append({'producto': producto, 'cantidad': item['cantidad'], 'precio': precio,
                          'observaciones': item.get('observaciones', ''), 'subtotal': subtotal,
                          'autorizado_por': permiso if precio != producto.precio else None})
    return resultado, total


def crear_pedido(asignacion, items, consumo, atencion=None, venta=None, codigo=None, tipo_atencion='CAJA'):
    pedido = Pedido.objects.create(asignacion=asignacion, atencion=atencion, venta=venta,
        tipo_consumo=consumo, tipo_atencion=tipo_atencion, codigo_operacion=codigo)
    ordenes = {}
    for item in items:
        producto = item['producto']
        destino = 'COCINA' if producto.requiere_preparacion else 'BARRA'
        if destino not in ordenes:
            ordenes[destino] = OrdenPreparacion.objects.create(pedido=pedido, destino=destino)
        DetallePedido.objects.create(pedido=pedido, producto=producto,
            orden_preparacion=ordenes[destino], cantidad=item['cantidad'], precio_unitario=item['precio'],
            observaciones=item['observaciones'])
    return pedido


def registrar_pagos(caja, ventas, pagos, total, codigo=None):
    if sum(p['monto'] for p in pagos) != total or not pagos or len(pagos) > 4:
        raise ValidationError('Los pagos deben coincidir con el total de la operación.')
    if total > 0 and any(p['monto'] <= 0 for p in pagos):
        raise ValidationError('Cada pago debe tener un monto positivo.')
    vuelto = 0
    pendientes = [[venta, monto] for venta, monto in ventas]
    for i, datos in enumerate(pagos):
        monto = datos['monto']
        recibido = datos.get('recibido', monto)
        if datos['medio'] == 'EFECTIVO':
            if recibido < monto:
                raise ValidationError('El efectivo recibido no cubre el pago.')
            vuelto += recibido - monto
            if vuelto > MAXIMO:
                raise ValidationError('El vuelto supera el máximo permitido.')
        elif recibido != monto:
            raise ValidationError('Solo el pago en efectivo permite vuelto.')
        pago = Pago.objects.create(caja=caja, monto=monto, medio_pago=datos['medio'],
            codigo_autorizacion=datos.get('autorizacion', ''), estado='APROBADO',
            codigo_operacion=codigo if i == 0 else None)
        MovimientoCaja.objects.create(caja=caja, pago=pago, monto=monto,
            tipo_movimiento='PAGO', descripcion='Pago ' + datos['medio'])
        restante = monto
        for pendiente in pendientes:
            aplicado = min(pendiente[1], restante)
            if aplicado or (total == 0 and len(pendientes) == 1):
                AplicacionPago.objects.create(pago=pago, venta=pendiente[0], monto_aplicado=aplicado)
            pendiente[1] -= aplicado
            restante -= aplicado
            if restante == 0:
                break
    return vuelto


def datos_venta(venta):
    return {
        'id': venta.pk, 'fecha': venta.fecha, 'total': venta.total,
        'estado_pago': venta.estado_pago, 'tipo_venta': venta.tipo_venta, 'vuelto': venta.vuelto,
        'pos': venta.asignacion.punto_venta.nombre,
        'estado': venta.estado_venta,
        'pagos': [{'medio': a.pago.medio_pago, 'monto': a.monto_aplicado}
                  for a in AplicacionPago.objects.filter(venta=venta, pago__estado='APROBADO').select_related('pago').order_by('pk')],
        'items': [{'nombre': d.producto.nombre, 'cantidad': d.cantidad, 'precio': d.precio_unitario,
                   'subtotal': d.subtotal} for d in venta.detalleventa_set.select_related('producto')],
        'tickets': [{'codigo': t.codigo, 'atraccion': t.atraccion.nombre,
                     'producto': t.detalle_venta.producto.nombre, 'fecha': t.fecha_emision, 'estado': t.estado}
                    for t in TicketAtraccion.objects.filter(detalle_venta__venta=venta).select_related('atraccion', 'detalle_venta__producto').order_by('pk')],
        'pedidos': list(venta.pedido_set.values_list('pk', flat=True)),
    }
