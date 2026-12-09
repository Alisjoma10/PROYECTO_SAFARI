from django.db import models
from operaciones.models import PuntoVenta


class Categoria(models.Model):

    id_categoria = models.AutoField(primary_key=True)
    tipo = models.CharField(max_length=50, choices=PuntoVenta.TIPOS)
    nombre = models.CharField(max_length=100)
    descripcion = models.CharField(max_length=255)
    estado = models.BooleanField(default=True)

    class Meta:
        db_table = 'categoria'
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
                name='ck_categoria_tipo_valido'
            )
        ]


    def __str__(self):
        return self.nombre

#-----------------------------------------------------

class Atraccion(models.Model):
    id_atraccion = models.AutoField(primary_key=True)
    nombre = models.CharField(max_length=100)
    descripcion = models.CharField(max_length=255)
    estado = models.BooleanField(default=True)

    class Meta:
        db_table = 'atraccion'


    def __str__(self):
        return self.nombre

#-------------------------------------------------------------7



class Producto(models.Model):
    id_producto = models.AutoField(primary_key=True)


    categoria = models.ForeignKey(
        Categoria,
        on_delete=models.PROTECT,
        db_column='id_categoria'
    )

    atraccion = models.ForeignKey(
        Atraccion,
        on_delete=models.PROTECT,
        db_column='id_atraccion',
        null=True,
        blank=True
    )


    nombre = models.CharField(max_length=150)
    descripcion = models.CharField(max_length=255)
    precio = models.PositiveIntegerField()
    requiere_preparacion = models.BooleanField(default=False)
    imagen = models.CharField(max_length=255, blank=True)
    estado = models.BooleanField(default=True)

    class Meta:
        db_table = 'producto'

    def __str__(self):
        return self.nombre

#.---------------------------------------------------------------




class Menu(models.Model):
    id_menu = models.AutoField(primary_key=True)


    punto_venta = models.ForeignKey(
        PuntoVenta,
        on_delete=models.PROTECT,
        db_column='id_punto_venta'
    )



    nombre = models.CharField(max_length=100)
    descripcion = models.CharField(max_length=255)
    estado = models.BooleanField(default=True)

    class Meta:
        db_table = 'menu'


    def __str__(self):
        return self.nombre



#_-------------------------------------------------------


class MenuProducto(models.Model):
    pk = models.CompositePrimaryKey('menu_id', 'producto_id')

    menu = models.ForeignKey(
        Menu,
        on_delete=models.PROTECT,
        db_column='id_menu'
    )


    producto = models.ForeignKey(
        Producto,
        on_delete=models.PROTECT,
        db_column='id_producto'
    )

    class Meta:
        db_table = 'menu_producto'

    def __str__(self):
        return f'{self.menu.nombre} - {self.producto.nombre}'
