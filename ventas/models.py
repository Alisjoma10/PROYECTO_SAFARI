from django.db import models
from django.utils import timezone
from operaciones.models import Caja, AsignacionPuntoVenta
from usuarios.models import Trabajador, Usuario
from productos.models import Producto



class Pago(models.Model):
    id_pago = models.AutoField(primary_key=True)
    codigo_operacion = models.UUIDField(null=True, blank=True, unique=True)


    caja = models.ForeignKey(
        Caja,
        on_delete=models.PROTECT,
        db_column='id_caja',
        null=True,
        blank=True
    )

    fecha = models.DateTimeField(default=timezone.now)
    monto = models.PositiveIntegerField()
    efectivo_recibido = models.PositiveIntegerField(null=True, blank=True)
    vuelto_entregado = models.PositiveIntegerField(null=True, blank=True)
    medio_pago = models.CharField(max_length=30)
    codigo_autorizacion = models.CharField(max_length=50, blank=True, default='')
    estado = models.CharField(max_length=20)


    class Meta:
        db_table = 'pago'

    def __str__(self):
        return f'Pago {self.id_pago} - ${self.monto}'

#_--------------------------------------------------------



class Venta(models.Model):
    id_venta = models.AutoField(primary_key=True)
    codigo_operacion = models.UUIDField(null=True, blank=True, unique=True)

    asignacion = models.ForeignKey(
        AsignacionPuntoVenta,
        on_delete=models.PROTECT,
        db_column='id_asignacion'
    )
    caja = models.ForeignKey(
        Caja, on_delete=models.PROTECT, db_column='id_caja',
        null=True, blank=True
    )

    trabajador = models.ForeignKey(
        Trabajador,
        on_delete=models.PROTECT,
        db_column='id_trabajador',
        null=True,
        blank=True
    )


    fecha = models.DateTimeField(default=timezone.now)
    total = models.PositiveIntegerField()
    vuelto = models.PositiveIntegerField(default=0)
    tipo_venta = models.CharField(max_length=30)
    modalidad_pago = models.CharField(max_length=30)
    estado_pago = models.CharField(max_length=20)
    estado_venta = models.CharField(max_length=20)

    class Meta:
        db_table = 'venta'


    def __str__(self):
        return f'Venta {self.id_venta} - ${self.total}'


#_----------------------------------------------------------------


class DetalleVenta(models.Model):
    id_detalle_venta = models.AutoField(primary_key=True)

    venta = models.ForeignKey(
        Venta,
        on_delete=models.PROTECT,
        db_column='id_venta'
    )


    producto = models.ForeignKey(
        Producto,
        on_delete=models.PROTECT,
        db_column='id_producto'
    )

    cantidad = models.PositiveIntegerField()
    precio_unitario = models.PositiveIntegerField()
    subtotal = models.PositiveIntegerField()
    autorizado_por = models.ForeignKey(Usuario, on_delete=models.PROTECT, null=True, blank=True, db_column="id_autorizador")


    class Meta:
        db_table = 'detalle_venta'

    def __str__(self):
        return f'{self.producto.nombre} - Cantidad: {self.cantidad}'

#-------------------------------------------------------------------------


class AplicacionPago(models.Model):
    id_aplicacion = models.AutoField(primary_key=True)

    pago = models.ForeignKey(
        Pago,
        on_delete=models.PROTECT,
        db_column='id_pago'
    )

    venta = models.ForeignKey(
        Venta,
        on_delete=models.PROTECT,
        db_column='id_venta'
    )



    monto_aplicado = models.PositiveIntegerField()

    class Meta:
        db_table = 'aplicacion_pago'

    def __str__(self):
        return f'Pago {self.pago.id_pago} - Venta {self.venta.id_venta}'
