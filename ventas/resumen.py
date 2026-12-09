from django.db.models import Sum
from ventas.models import Venta, Pago
from operaciones.models import MovimientoCaja


def resumen_caja(caja):
    ventas = Venta.objects.filter(caja=caja, estado_venta='COMPLETADA')
    pagos = Pago.objects.filter(caja=caja, estado='APROBADO')
    medios = {}
    for pago in pagos.values('medio_pago').annotate(total=Sum('monto')):
        medios[pago['medio_pago']] = pago['total']
    movimientos = MovimientoCaja.objects.filter(caja=caja)
    ingresos = movimientos.filter(tipo_movimiento='INGRESO').aggregate(total=Sum('monto'))['total'] or 0
    retiros = movimientos.filter(tipo_movimiento='RETIRO').aggregate(total=Sum('monto'))['total'] or 0
    esperado = caja.monto_inicial + medios.get('EFECTIVO', 0) + ingresos - retiros
    return {
        'ventas': ventas.count(),
        'total_ventas': ventas.aggregate(total=Sum('total'))['total'] or 0,
        'pagos': medios, 'ingresos': ingresos, 'retiros': retiros,
        'efectivo_esperado': esperado,
        'diferencia': caja.monto_final - esperado if caja.monto_final is not None else None,
    }
