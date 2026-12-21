from django.core.exceptions import ValidationError
from django.utils import timezone
from restaurante.models import Mesa, AtencionMesa, OcupacionMesa, Pedido


def ocupar_mesa(mesa_id, punto, usuario):
    mesa = Mesa.objects.select_for_update().filter(pk=mesa_id, punto_venta=punto).first()
    if not mesa or mesa.estado == 'INACTIVA':
        raise ValidationError('La mesa no está habilitada en este restaurante.')
    ocupacion = OcupacionMesa.objects.filter(mesa=mesa, fecha_fin__isnull=True).select_related('atencion').first()
    if ocupacion:
        return ocupacion.atencion
    if mesa.estado != 'DISPONIBLE':
        raise ValidationError('La mesa no está disponible.')
    atencion = AtencionMesa.objects.create(usuario=usuario)
    OcupacionMesa.objects.create(atencion=atencion, mesa=mesa)
    mesa.estado = 'OCUPADA'
    mesa.save(update_fields=['estado'])
    return atencion


def datos_mesa(mesa):
    ocupacion = OcupacionMesa.objects.filter(mesa=mesa, fecha_fin__isnull=True).first()
    pedidos = list(Pedido.objects.filter(atencion_id=ocupacion.atencion_id).exclude(estado='CANCELADO').prefetch_related('detallepedido_set')) if ocupacion else []
    totales = [(p, sum(d.cantidad * d.precio_unitario for d in p.detallepedido_set.all())) for p in pedidos]
    return {'cantidad_pedidos': len(pedidos), 'total_cuenta': sum(t for p, t in totales),
            'pendiente_cobro': sum(t for p, t in totales if not p.venta_id),
            'puede_finalizar': bool(ocupacion) and all(p.venta_id and p.estado == 'ENTREGADO' for p in pedidos),
            'id': mesa.pk, 'identificador': mesa.identificador, 'capacidad': mesa.capacidad,
            'estado': mesa.estado, 'punto_venta': mesa.punto_venta_id,
            'pos': mesa.punto_venta.nombre,
            'atencion': ocupacion.atencion_id if ocupacion else None,
            'desde': ocupacion.fecha_inicio if ocupacion else None}


def datos_pedido(pedido):
    ocupacion = OcupacionMesa.objects.filter(atencion=pedido.atencion, fecha_fin__isnull=True).select_related('mesa').first() if pedido.atencion_id else None
    items = list(pedido.detallepedido_set.select_related('producto'))
    return {'id': pedido.pk, 'fecha': pedido.fecha, 'estado': pedido.estado,
            'fecha_entrega': pedido.fecha_entrega, 'tipo_consumo': pedido.tipo_consumo,
            'tipo_atencion': pedido.tipo_atencion, 'atencion_id': pedido.atencion_id, 'mesa': ocupacion.mesa.identificador if ocupacion else None,
            'venta_id': pedido.venta_id, 'total': sum(d.cantidad * d.precio_unitario for d in items),
            'items': [{'nombre': d.producto.nombre, 'cantidad': d.cantidad, 'precio': d.precio_unitario,
                       'observaciones': d.observaciones} for d in items],
            'ordenes': [{'id': o.pk, 'destino': o.destino, 'estado': o.estado,
                        'items': [{'nombre': d.producto.nombre, 'cantidad': d.cantidad, 'observaciones': d.observaciones} for d in o.detallepedido_set.select_related('producto')]}
                        for o in pedido.ordenpreparacion_set.all()]}
