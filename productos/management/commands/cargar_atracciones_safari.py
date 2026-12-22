from django.core.management.base import BaseCommand, CommandError
from django.db import connection, transaction
from django.db.models import Q

from operaciones.models import PuntoVenta
from productos.models import Atraccion, Categoria, Menu, MenuProducto, Producto


# Fuente: https://www.parquesafari.cl/atracciones
# Valores consultados el 08-12-2026. No incluye entrada general al parque.
WIX = 'https://static.wixstatic.com/media/'

ATRACCIONES = [
    (
        'Safari Expedition', 7000,
        'Recorrido temático en bote eléctrico con guía, animales y figuras animatrónicas.',
        '1ef62a_25ad271fe0004fcaac7daa3f39f8cf70~mv2.jpeg',
        ['Safari Expedition'],
        ['Safari Expedition', 'Entrada Safari Expedition'],
    ),
    (
        'Safari Jurásico', 7000,
        'Recorrido en vehículo para conocer dinosaurios animatrónicos de tamaño real.',
        '586d56_e159c2041a5b44449dfe70c7a7a14788~mv2.jpg',
        ['Safari Jurásico', 'Safari Jurasico'],
        ['Safari Jurásico', 'Safari Jurasico', 'Entrada Safari Jurásico'],
    ),
    (
        'Safari Felinos', 8000,
        'Experiencia en vehículo acondicionado para observar leones africanos de cerca.',
        '586d56_03b848e9572e47fd9f5b78a6a82611d6~mv2.jpg',
        ['Safari Felinos', 'Safari de felinos', 'Safari de leones', 'Safari Leones', 'Safari de grandes felinos', 'Safari Grandes Felinos'],
        ['Safari Felinos', 'Entrada Safari Felinos', 'Safari de leones', 'Safari Leones', 'Safari Leones Adulto', 'Safari de leones adulto', 'Safari Felinos Adulto'],
    ),
    (
        'Safari Herbívoros', 7000,
        'Recorrido en vehículo para observar animales herbívoros, incluida la jirafa Shaka.',
        '586d56_54a1f90465534739a904c668f94342ae~mv2.jpg',
        ['Safari Herbívoros', 'Safari Herbivoros', 'Safari de herbívoros', 'Safari de herbivoros'],
        ['Safari Herbívoros', 'Safari Herbivoros', 'Entrada Safari Herbívoros', 'Safari de herbívoros', 'Safari de herbivoros'],
    ),
]


def buscar_por_nombres(modelo, nombres):
    filtro = Q()
    for nombre in nombres:
        filtro |= Q(nombre__iexact=nombre)
    encontrados = list(modelo.objects.filter(filtro, eliminado=False).order_by('pk')[:2])
    if len(encontrados) > 1:
        raise CommandError(f'Hay registros duplicados o ambiguos para {nombres[0]}. Revísalos antes de cargar.')
    return encontrados[0] if encontrados else None


class Command(BaseCommand):
    help = 'Carga las cuatro experiencias publicadas en el catálogo oficial del Parque Safari.'

    def add_arguments(self, parser):
        parser.add_argument('--aplicar', action='store_true', help='Guarda los cambios en la base de datos.')

    def revisar(self):
        registros = []
        for nombre, precio, descripcion, imagen, nombres_atraccion, nombres_producto in ATRACCIONES:
            atraccion = buscar_por_nombres(Atraccion, nombres_atraccion)
            producto = buscar_por_nombres(Producto, nombres_producto)
            if producto and (not atraccion or producto.atraccion_id != atraccion.pk):
                raise CommandError(f'El producto {producto.nombre} tiene una asociación distinta. Revísalo antes de cargar.')
            if producto and MenuProducto.objects.filter(producto=producto).exclude(menu__punto_venta__tipo='ATRACCIONES').exists():
                raise CommandError(f'El producto {producto.nombre} pertenece a un menú incompatible.')
            if atraccion:
                otros = Producto.objects.filter(atraccion=atraccion, eliminado=False)
                if producto:
                    otros = otros.exclude(pk=producto.pk)
                for otro in otros:
                    self.stdout.write(self.style.WARNING(f'Otra entrada existente, se conservará: {otro.nombre}'))
            registros.append((nombre, precio, descripcion, imagen, atraccion, producto))
        return registros

    def handle(self, *args, **options):
        self.stdout.write(f'Base de datos: {connection.settings_dict["NAME"]}')
        if not options['aplicar']:
            for nombre, precio, _, _, atraccion, producto in self.revisar():
                self.stdout.write(f'{nombre}: ${precio} | Atracción: {atraccion.nombre if atraccion else "nueva"} | Producto: {producto.nombre if producto else "nuevo"}')
            self.stdout.write('Simulación: no se modificó la base de datos. Usa --aplicar para guardar.')
            return

        with transaction.atomic():
            registros = self.revisar()
            punto, _ = PuntoVenta.objects.get_or_create(
                nombre='Atracciones', defaults={'tipo': 'ATRACCIONES', 'estado': True}
            )
            if punto.tipo != 'ATRACCIONES' or not punto.estado:
                raise CommandError('El POS Atracciones debe estar activo y tener el tipo ATRACCIONES.')
            menu, _ = Menu.objects.get_or_create(
                nombre='Entradas y tickets', punto_venta=punto,
                defaults={'descripcion': 'Experiencias del parque.', 'estado': True}
            )
            categoria, _ = Categoria.objects.get_or_create(
                nombre='Entradas y tickets', tipo='ATRACCIONES',
                defaults={'descripcion': 'Entradas para las atracciones.', 'estado': True}
            )
            if not menu.estado or not categoria.estado:
                raise CommandError('El menú y la categoría de entradas deben estar activos.')

            for nombre, precio, descripcion, imagen, atraccion, producto in registros:
                if not atraccion:
                    atraccion = Atraccion.objects.create(nombre=nombre, descripcion=descripcion, estado=True)
                else:
                    atraccion.nombre = nombre
                    atraccion.descripcion = descripcion
                    atraccion.estado = True
                    atraccion.save(update_fields=['nombre', 'descripcion', 'estado'])

                if not producto:
                    producto = Producto.objects.create(
                        nombre=nombre, descripcion=descripcion, precio=precio,
                        imagen="/imagenes/atracciones/" + imagen.split("~")[0] + ".webp", categoria=categoria, atraccion=atraccion,
                        requiere_preparacion=False, estado=True,
                    )
                else:
                    producto.nombre = nombre
                    producto.descripcion = descripcion
                    producto.precio = precio
                    # Conservar una fotografía local que el administrador ya haya cargado.
                    if not producto.imagen.startswith('/media/'):
                        producto.imagen = "/imagenes/atracciones/" + imagen.split("~")[0] + ".webp"
                    producto.categoria = categoria
                    producto.requiere_preparacion = False
                    producto.estado = True
                    producto.save(update_fields=['nombre', 'descripcion', 'precio', 'imagen', 'categoria', 'requiere_preparacion', 'estado'])

                MenuProducto.objects.get_or_create(menu=menu, producto=producto)
                self.stdout.write(f'{nombre}: ${precio} | producto #{producto.pk}')

        self.stdout.write(self.style.SUCCESS('Catálogo de atracciones cargado correctamente.'))
