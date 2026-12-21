from datetime import date, datetime, time, timedelta
from django.db.models import Sum
from rest_framework.decorators import api_view, authentication_classes, permission_classes
from rest_framework.authentication import SessionAuthentication
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from usuarios.permisos import obtener_rol
from operaciones.servicios_jornada import fecha_local, ZONA_CHILE
from ventas.models import Venta, DetalleVenta, AplicacionPago
from ventas.servicios import datos_venta
from restaurante.models import Pedido


@api_view(['GET'])
@authentication_classes([SessionAuthentication])
@permission_classes([IsAuthenticated])
def reportes_api(request):
    if obtener_rol(request.user) != 'ADMINISTRADOR':
        return Response({'error': 'Acceso denegado.'}, status=403)
    try:
        inicio = date.fromisoformat(request.GET.get('inicio', fecha_local().isoformat()))
        fin = date.fromisoformat(request.GET.get('fin', fecha_local().isoformat()))
        if inicio > fin:
            raise ValueError()
        desde = datetime.combine(inicio, time.min, tzinfo=ZONA_CHILE)
        hasta = datetime.combine(fin + timedelta(days=1), time.min, tzinfo=ZONA_CHILE)
        punto = request.GET.get('punto', '')
        if punto and (not punto.isascii() or not punto.isdecimal() or int(punto) > 2147483647):
            raise ValueError()
    except (ValueError, OverflowError):
        return Response({'error': 'Rango de fechas o POS inválido.'}, status=400)
    ventas = Venta.objects.filter(fecha__gte=desde, fecha__lt=hasta).select_related('asignacion__punto_venta').order_by('-fecha')
    pedidos = Pedido.objects.filter(fecha__gte=desde, fecha__lt=hasta)
    if punto:
        ventas = ventas.filter(asignacion__punto_venta_id=int(punto))
        pedidos = pedidos.filter(asignacion__punto_venta_id=int(punto))
    completadas = ventas.filter(estado_venta='COMPLETADA')
    total = completadas.aggregate(total=Sum('total'))['total'] or 0
    cantidad = completadas.count()
    ranking = list(DetalleVenta.objects.filter(venta__in=completadas).values('producto__nombre').annotate(cantidad=Sum('cantidad'), total=Sum('subtotal')).order_by('-cantidad')[:20])
    entregados = list(pedidos.filter(fecha_entrega__isnull=False).values_list('fecha', 'fecha_entrega'))
    minutos = round(sum((fin - inicio).total_seconds() for inicio, fin in entregados) / len(entregados) / 60, 1) if entregados else None
    aplicaciones = AplicacionPago.objects.filter(pago__fecha__gte=desde, pago__fecha__lt=hasta, pago__estado="APROBADO")
    if punto:
        aplicaciones = aplicaciones.filter(venta__asignacion__punto_venta_id=int(punto))
    recaudacion = aplicaciones.aggregate(total=Sum("monto_aplicado"))["total"] or 0
    return Response({'recaudacion': recaudacion, 'ventas': cantidad, 'total': total, 'ticket_promedio': round(total / cantidad) if cantidad else 0,
        'pedidos': pedidos.count(), 'tiempo_promedio': minutos, 'ranking': ranking,
        'historial': [dict(datos_venta(v), estado=v.estado_venta, usuario=v.asignacion.jornada.usuario.nombre) for v in ventas[:500]],
        'total_registros': ventas.count()})
