from django.db import models
from django.utils import timezone
from usuarios.models import Usuario


class JornadaGeneral(models.Model):
    id_jornada_general = models.AutoField(primary_key=True)
    fecha = models.DateField(unique=True)
    fecha_inicio = models.DateTimeField(default=timezone.now)
    fecha_fin = models.DateTimeField(null=True, blank=True)
    estado = models.CharField(max_length=20, default='ACTIVA')

    class Meta:
        db_table = 'jornada_general'

    def __str__(self):
        return f'Jornada general {self.fecha}'


# ---------------------------------------------------------


class Jornada(models.Model):
    id_jornada = models.AutoField(primary_key=True)

    usuario = models.ForeignKey(
        Usuario,
        on_delete=models.PROTECT,
        db_column='id_usuario'
    )

    jornada_general = models.ForeignKey(
        JornadaGeneral,
        on_delete=models.PROTECT,
        db_column='id_jornada_general',
        null=True,
        blank=True
    )

    fecha_inicio = models.DateTimeField(default=timezone.now)
    fecha_fin = models.DateTimeField(null=True, blank=True)
    estado = models.CharField(max_length=20, default='ACTIVA')

    class Meta:
        db_table = 'jornada'
        constraints = [
            models.UniqueConstraint(
                fields=['jornada_general', 'usuario'],
                name='uq_jornada_general_usuario'
            )
        ]

    def __str__(self):
        return f'Jornada {self.id_jornada} - {self.usuario.nombre}'


# ---------------------------------------------------------



class PuntoVenta(models.Model):
    TIPOS = [
        ('RESTAURANTE', 'Restaurante'),
        ('COMIDA_RAPIDA', 'Comida rapida'),
        ('ATRACCIONES', 'Atracciones'),
        ('TIENDA', 'Tienda'),
    ]

    id_punto_venta = models.AutoField(primary_key=True)
    nombre = models.CharField(max_length=100, unique=True)
    tipo = models.CharField(max_length=50, choices=TIPOS)
    estado = models.BooleanField(default=True)

    class Meta:
        db_table = 'punto_venta'
        constraints = [
            models.CheckConstraint(
                condition=models.Q(
                    tipo__in=[
                        'RESTAURANTE',
                        'COMIDA_RAPIDA',
                        'ATRACCIONES',
                        'TIENDA',
                    ]
                ),
                name='ck_tipo_punto_venta_valido'
            )
        ]

    def __str__(self):
        return self.nombre



# ---------------------------------------------------------


class AsignacionPuntoVenta(models.Model):
    id_asignacion = models.AutoField(primary_key=True)

    jornada = models.ForeignKey(
        Jornada,
        on_delete=models.PROTECT,
        db_column='id_jornada'
    )

    punto_venta = models.ForeignKey(
        PuntoVenta,
        on_delete=models.PROTECT,
        db_column='id_punto_venta'
    )

    fecha_inicio = models.DateTimeField(default=timezone.now)
    fecha_fin = models.DateTimeField(null=True, blank=True)
    estado = models.CharField(max_length=20, default='ACTIVA')

    class Meta:
        db_table = 'asignacion_punto_venta'

    def __str__(self):
        return f'{self.jornada.usuario.nombre} - {self.punto_venta.nombre}'


# ---------------------------------------------------------


class Caja(models.Model):
    id_caja = models.AutoField(primary_key=True)

    jornada = models.ForeignKey(
        Jornada,
        on_delete=models.PROTECT,
        db_column='id_jornada'
    )

    monto_inicial = models.PositiveIntegerField()
    monto_final = models.PositiveIntegerField(null=True, blank=True)
    fecha_apertura = models.DateTimeField(default=timezone.now)
    fecha_cierre = models.DateTimeField(null=True, blank=True)
    estado = models.CharField(max_length=20, default='ABIERTA')

    tipo_cierre = models.CharField(
        max_length=12,
        blank=True,
        default=''
    )

    class Meta:
        db_table = 'caja'

    def __str__(self):
        return f'Caja {self.id_caja} - {self.jornada.usuario.nombre}'


# ---------------------------------------------------------


class MovimientoCaja(models.Model):
    id_movimiento = models.AutoField(primary_key=True)

    caja = models.ForeignKey(
        Caja,
        on_delete=models.PROTECT,
        db_column='id_caja'
    )

    pago = models.OneToOneField(
        'ventas.Pago',
        on_delete=models.PROTECT,
        db_column='id_pago',
        null=True,
        blank=True
    )

    tipo_movimiento = models.CharField(max_length=30)
    monto = models.PositiveIntegerField()
    fecha = models.DateTimeField(default=timezone.now)
    descripcion = models.CharField(max_length=255)

    class Meta:
        db_table = 'movimiento_caja'

    def __str__(self):
        return f'{self.tipo_movimiento} - ${self.monto}'