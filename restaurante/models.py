from django.db import models
from django.utils import timezone
from usuarios.models import Usuario
from operaciones.models import PuntoVenta, AsignacionPuntoVenta
from productos.models import Producto
from ventas.models import Venta



class Mesa(models.Model):
    id_mesa = models.AutoField(primary_key=True)


    punto_venta = models.ForeignKey(
        PuntoVenta,
        on_delete=models.PROTECT,
        db_column='id_punto_venta'
    )
    identificador = models.CharField(max_length=30)
    capacidad = models.PositiveIntegerField()
    estado = models.CharField(max_length=20, default='DISPONIBLE')
    habilitada = models.BooleanField(default=False)

    class Meta:
        db_table = 'mesa'

    def __str__(self):
        return self.identificador

#--------------------------------------------------------------7



class AtencionMesa(models.Model):

    id_atencion = models.AutoField(primary_key=True)


    usuario = models.ForeignKey(
        Usuario,
        on_delete=models.PROTECT,
        db_column='id_usuario'
    )
    fecha_inicio = models.DateTimeField(default=timezone.now)
    fecha_fin = models.DateTimeField(null=True, blank=True)
    estado = models.CharField(max_length=20, default='ABIERTA')

    class Meta:
        db_table = 'atencion_mesa'


    def __str__(self):
        return f'Atencion {self.id_atencion}'

#_----------------------------------------------------------------


class OcupacionMesa(models.Model):
    id_ocupacion = models.AutoField(primary_key=True)
    atencion = models.ForeignKey(
        AtencionMesa,
        on_delete=models.PROTECT,
        db_column='id_atencion'
    )


    mesa = models.ForeignKey(
        Mesa,
        on_delete=models.PROTECT,
        db_column='id_mesa'
    )
    fecha_inicio = models.DateTimeField(default=timezone.now)
    fecha_fin = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = 'ocupacion_mesa'

    def __str__(self):
        return f'{self.mesa.identificador} - Atencion {self.atencion.id_atencion}'

#--------------------------------------------------------------------------.


class Pedido(models.Model):
    id_pedido = models.AutoField(primary_key=True)
    codigo_operacion = models.UUIDField(null=True, blank=True, unique=True)
    fecha_entrega = models.DateTimeField(null=True, blank=True)


    asignacion = models.ForeignKey(
        AsignacionPuntoVenta,
        on_delete=models.PROTECT,
        db_column='id_asignacion'
    )
    atencion = models.ForeignKey(
        AtencionMesa,
        on_delete=models.PROTECT,
        db_column='id_atencion',
        null=True,
        blank=True
    )

    venta = models.ForeignKey(
        Venta,
        on_delete=models.PROTECT,
        db_column='id_venta',
        null=True,
        blank=True
    )


    fecha = models.DateTimeField(default=timezone.now)

    tipo_consumo = models.CharField(
        max_length=20,
        choices=[
            ('PARA_SERVIR', 'Para servir'),
            ('PARA_LLEVAR', 'Para llevar')
        ]
    )
    tipo_atencion = models.CharField(
        max_length=20,
        choices=[
            ('CAJA', 'Caja'),
            ('GARZON', 'Garzon')
        ]
    )

    estado = models.CharField(max_length=20, default='PENDIENTE')
    observaciones = models.CharField(max_length=255, blank=True)

    class Meta:
        db_table = 'pedido'

    def __str__(self):
        return f'Pedido {self.id_pedido}'

#_-------------------------------------------------------------------


class OrdenPreparacion(models.Model):
    id_orden = models.AutoField(primary_key=True)

    pedido = models.ForeignKey(
        Pedido,
        on_delete=models.PROTECT,
        db_column='id_pedido'
    )
    destino = models.CharField(max_length=50)
    fecha_envio = models.DateTimeField(default=timezone.now)
    estado = models.CharField(max_length=20, default='PENDIENTE')


    class Meta:
        db_table = 'orden_preparacion'

    def __str__(self):
        return f'Orden {self.id_orden} - {self.destino}'


#-------------------------------------------------------------------------7

class DetallePedido(models.Model):
    id_detalle_pedido = models.AutoField(primary_key=True)

    pedido = models.ForeignKey(
        Pedido,
        on_delete=models.PROTECT,
        db_column='id_pedido'
    )

    producto = models.ForeignKey(
        Producto,
        on_delete=models.PROTECT,
        db_column='id_producto'
    )

    orden_preparacion = models.ForeignKey(
        OrdenPreparacion,
        on_delete=models.PROTECT,
        db_column='id_orden_preparacion',
        null=True,
        blank=True
    )

    cantidad = models.PositiveIntegerField()
    precio_unitario = models.PositiveIntegerField(default=0)
    observaciones = models.CharField(max_length=255, blank=True)
    estado = models.CharField(max_length=20, default='PENDIENTE')

    class Meta:
        db_table = 'detalle_pedido'

    def __str__(self):
        return f'{self.producto.nombre} - Cantidad: {self.cantidad}'
