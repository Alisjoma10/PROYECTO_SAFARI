from django.db import models
from django.utils import timezone
from productos.models import Atraccion
from ventas.models import DetalleVenta



class TicketAtraccion(models.Model):
    id_ticket = models.AutoField(primary_key=True)

    atraccion = models.ForeignKey(
        Atraccion,
        on_delete=models.PROTECT,
        db_column='id_atraccion'
    )
    detalle_venta = models.ForeignKey(
        DetalleVenta,
        on_delete=models.PROTECT,
        db_column='id_detalle_venta'
    )


    codigo = models.CharField(max_length=50, unique=True)
    fecha_emision = models.DateTimeField(default=timezone.now)

    estado = models.CharField(
        max_length=20,
        choices=[
            ('EMITIDO', 'Emitido'),
            ('ANULADO', 'Anulado')
        ],
        default='EMITIDO'
    )

    class Meta:
        db_table = 'ticket_atraccion'

    def __str__(self):
        return self.codigo
