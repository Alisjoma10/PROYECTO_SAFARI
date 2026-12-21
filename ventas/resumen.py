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
    efectivo = pagos.filter(medio_pago='EFECTIVO')
    # El monto del pago es neto. Las operaciones antiguas pueden no tener
    # el desglose de recibido/vuelto; no inventamos ese dato.
    completos = not efectivo.filter(efectivo_recibido__isnull=True).exists() and not efectivo.filter(vuelto_entregado__isnull=True).exists()
    recibido = (efectivo.aggregate(total=Sum('efectivo_recibido'))['total'] or 0) if completos else None
    vuelto = (efectivo.aggregate(total=Sum('vuelto_entregado'))['total'] or 0) if completos else None
    neto = recibido - vuelto if completos else medios.get('EFECTIVO', 0)
    esperado = caja.monto_inicial + neto + ingresos - retiros
    return {
        'ventas': ventas.count(),
        'total_ventas': ventas.aggregate(total=Sum('total'))['total'] or 0,
        'pagos': medios, 'ingresos': ingresos, 'retiros': retiros,
        'efectivo_recibido': recibido, 'vuelto_entregado': vuelto,
        'efectivo_neto': neto, 'total_recaudado': sum(medios.values()),
        'efectivo_esperado': esperado,
        'cuadratura': ('PENDIENTE' if caja.monto_final is None else 'CUADRADA' if caja.monto_final == esperado else 'SOBRANTE' if caja.monto_final > esperado else 'FALTANTE'),
        'diferencia': caja.monto_final - esperado if caja.monto_final is not None else None,
    }
