from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from operaciones.models import PuntoVenta
from productos.models import Categoria, Menu, MenuProducto, Producto
from usuarios.models import Rol


# Fotografias del sitio oficial del Parque Safari.

WIX = "https://static.wixstatic.com/media/"


CATALOG = [

    {
        "menu": "Master Zoo",
        "menu_descripcion": "Carta del restaurante Master Zoo de Parque Safari.",
        "categoria": "Platos principales",
        "categoria_descripcion": "Platos y preparaciones principales del restaurante.",

        "productos": [
            ("Filete de res salteado al wok", "Filete de res salteado con cebollín y champiñones, acompañado de arroz blanco y papas rústicas.", 14500, "586d56_c7ac3fb3737144cd91677d7605fab82d~mv2.jpg"),

            ("Costillas de cerdo", "Costillas de cerdo con salsa BBQ y guarnición a elección.", 13000, "586d56_8c7aead030fd4c2499194cfce083b053~mv2.jpg"),

            ("Plateada de vacuno", "Plateada de vacuno cocinada lentamente con guarnición a elección.", 13500, "586d56_b7ece326412d49c59bdec8f2fd1b4941~mv2.jpg"),

            ("Pechuga de pollo a la plancha", "Pechuga de pollo a la plancha con guarnición a elección.", 9500, "586d56_8050df8d8d1b4a259f1052108ca15114~mv2.jpg"),

            ("Ensalada César", "Lechuga romana, salsa César, crutones y queso parmesano.", 8990, "586d56_3ec0e6628738482fa5a3c6561bef3fbe~mv2.jpg"),

            ("Safari Burger", "Hamburguesa de res, salsa de la casa, cheddar, vegetales y papas fritas.", 9500, "586d56_7799c5c528b04c2298df8ae8d3f5dfee~mv2.jpg"),

            ("Menú niños", "Pechuga de pollo a la plancha acompañada de papas fritas.", 9500, "586d56_35301c8ca07b4c5f983912f97b6011ff~mv2.jpg"),

            ("Ensalada fresca", "Mix de hojas verdes, tomate, pepino, choclo y zanahoria.", 7500, "586d56_b9880740183742958be12b39b153272b~mv2.jpg"),
        ],
    },

    {
        "menu": "Master Zoo",
        "menu_descripcion": "Carta del restaurante Master Zoo de Parque Safari.",
        "categoria": "Acompañamientos",
        "categoria_descripcion": "Agregados y acompañamientos disponibles en Master Zoo.",

        "productos": [
            ("Arroz blanco", "Porción de arroz blanco.", 2500, "586d56_a8d8e040a1e74d1eb11ff14a55e94837~mv2.jpg"),

            ("Papas fritas (agregado)", "Porción de papas fritas como agregado.", 3500, "586d56_a8d8e040a1e74d1eb11ff14a55e94837~mv2.jpg"),

            ("Puré", "Porción de puré.", 2500, "586d56_a8d8e040a1e74d1eb11ff14a55e94837~mv2.jpg"),

            ("Verduras salteadas y papas rústicas", "Porción de verduras salteadas y papas rústicas.", 3500, "586d56_a8d8e040a1e74d1eb11ff14a55e94837~mv2.jpg"),
        ],
    },

    {
        "menu": "Master Zoo",
        "menu_descripcion": "Carta del restaurante Master Zoo de Parque Safari.",
        "categoria": "Postres",
        "categoria_descripcion": "Postres y helados del restaurante.",

        "productos": [
            ("Celestino", "Panqueques con manjar, helado, salsa de chocolate y crema chantillí.", 4500, "586d56_b10bba9938d644de82ebdbb3f164d96a~mv2.jpg"),

            ("Copa de helado", "Copa de helado a elección, según disponibilidad.", 5500, "586d56_a55e54c01fb1448b9da9cafd1fbf3b2a~mv2.jpg"),
        ],
    },

    {
        "menu": "Master Zoo",
        "menu_descripcion": "Carta del restaurante Master Zoo de Parque Safari.",
        "categoria": "Bebidas",
        "categoria_descripcion": "Bebidas frías y calientes del restaurante.",

        "productos": [
            ("Jugos naturales", "Jugo natural de pulpa, variedades según disponibilidad.", 3500, "586d56_1756ac3ee2804a2085fdf975775efaf7~mv2.jpg"),

            ("Bebida en lata", "Bebidas en lata, variedades.", 2000, "586d56_a53138805dbc4b758e1013af30d217ad~mv2.jpg"),

            ("Agua con o sin gas", "Agua mineral con gas o sin gas.", 2000, "586d56_a53138805dbc4b758e1013af30d217ad~mv2.jpg"),

            ("Agua con sabores", "Agua saborizada, variedades.", 2000, "586d56_a53138805dbc4b758e1013af30d217ad~mv2.jpg"),

            ("Té o café", "Té o café, variedades.", 2000, "586d56_a53138805dbc4b758e1013af30d217ad~mv2.jpg"),
        ],
    },

    {
        "menu": "Mc Safari",
        "menu_descripcion": "Carta de comida rápida Mc Safari de Parque Safari.",
        "categoria": "Hamburguesas",
        "categoria_descripcion": "Hamburguesas de la carta Mc Safari, con opción sola o con papas fritas.",

        "productos": [
            ("Doble Mister T (solo)", "Hamburguesa doble con doble cheddar, pepinillo y salsa BBQ.", 7500, "586d56_9ab7bb928d914dc7988ba5ca9ccf2af6~mv2.jpg"),

            ("Doble Mister T + papas fritas", "Hamburguesa doble con doble cheddar, pepinillo y salsa BBQ, acompañada de papas fritas.", 9500, "586d56_9ab7bb928d914dc7988ba5ca9ccf2af6~mv2.jpg"),

            ("Shaka (solo)", "Hamburguesa con tomate, lechuga, cebolla morada y pepinillo.", 5500, "586d56_5348b70b5e6e45d79dcff776a9bb3587~mv2.jpg"),

            ("Shaka + papas fritas", "Hamburguesa con tomate, lechuga, cebolla morada y pepinillo, acompañada de papas fritas.", 7500, "586d56_5348b70b5e6e45d79dcff776a9bb3587~mv2.jpg"),

            ("Guapo (solo)", "Hamburguesa con cheddar, tocino y salsa BBQ.", 6500, "586d56_502a9eec6ea44c89a4b1dbad726ed8d5~mv2.jpg"),

            ("Guapo + papas fritas", "Hamburguesa con cheddar, tocino y salsa BBQ, acompañada de papas fritas.", 8500, "586d56_502a9eec6ea44c89a4b1dbad726ed8d5~mv2.jpg"),

            ("Sisay (solo)", "Hamburguesa con salsa BBQ, tocino, cheddar y aros de cebolla.", 7000, "586d56_9b03ce96c32d47cda07b04aa0829904b~mv2.jpg"),

            ("Sisay + papas fritas", "Hamburguesa con salsa BBQ, tocino, cheddar y aros de cebolla, acompañada de papas fritas.", 9000, "586d56_9b03ce96c32d47cda07b04aa0829904b~mv2.jpg"),

            ("Hamburguesa queso (solo)", "Hamburguesa con queso cheddar.", 5500, "586d56_830ef34c9c354299a0ad61600ea42fa5~mv2.jpg"),

            ("Hamburguesa queso + papas fritas", "Hamburguesa con queso cheddar, acompañada de papas fritas.", 7500, "586d56_830ef34c9c354299a0ad61600ea42fa5~mv2.jpg"),

            ("Hamburguesa italiana (solo)", "Hamburguesa con tomate y palta.", 5500, "586d56_62ed16f392c54de387037c30c60a4a7b~mv2.jpg"),

            ("Hamburguesa italiana + papas fritas", "Hamburguesa con tomate y palta, acompañada de papas fritas.", 7500, "586d56_62ed16f392c54de387037c30c60a4a7b~mv2.jpg"),
        ],
    },

    {
        "menu": "Mc Safari",
        "menu_descripcion": "Carta de comida rápida Mc Safari de Parque Safari.",
        "categoria": "Acompañamientos y snacks",
        "categoria_descripcion": "Papas, nuggets, empanadas y otros acompañamientos de Mc Safari.",

        "productos": [
            ("Canasto Mac", "Papas fritas, 6 empanadas, 5 aros de cebolla y 5 nuggets.", 9000, "586d56_59d838433e4e4bacb398e5fdb9e8279b~mv2.jpg"),

            ("Papas Mac", "Papas fritas con tocino, queso cheddar, tomate y ciboulette.", 7000, "586d56_8ccbabf387b74c5bb2b144bb9fd42b32~mv2.jpg"),

            ("Salchipapas", "Papas fritas y porción de vienesas.", 6000, "586d56_f6b26dd79c7d4679aa65411ffc0f9051~mv2.jpg"),

            ("Papas fritas", "Porción de papas fritas.", 4500, "586d56_0564aaa7bfde42c184587bdae5e076ad~mv2.jpg"),

            ("Papas fritas y nuggets", "Papas fritas y 5 unidades de nuggets.", 6000, "586d56_b8bd6afaf515427c8fe89b9e8dc7dbf1~mv2.jpg"),

            ("Nuggets", "Porción de 10 unidades de nuggets.", 3500, "586d56_7b6b864c45324010b8c784089b93597b~mv2.jpg"),

            ("Empanadas de queso", "Porción de 6 empanadas de queso.", 3000, "586d56_48c372602c3e416aa324051e256ea4f3~mv2.jpg"),
        ],
    },
]


class Command(BaseCommand):

    help = "Carga los puntos de venta, menús, categorías y productos del Parque Safari."

    def add_arguments(self, parser):

        parser.add_argument(
            "--actualizar",
            action="store_true",
            help="Actualiza los datos de los productos existentes.",
        )

    @transaction.atomic
    def handle(self, *args, **options):

        actualizar = options["actualizar"]

        creados = 0
        actualizados = 0
        existentes = 0
        relaciones = 0

        menus_cache = {}
        categorias_cache = {}

        for nombre, descripcion in {
            'ADMINISTRADOR': 'Administración general', 'CAJERO': 'Ventas y cajas',
            'MESERO': 'Atención de mesas'
        }.items():
            Rol.objects.get_or_create(nombre=nombre, defaults={'descripcion': descripcion})

        # Crear los tres puntos de venta.

        restaurante, _ = PuntoVenta.objects.get_or_create(
            nombre="Restaurante",
            defaults={
                "tipo": "RESTAURANTE",
                "estado": True
            }
        )

        atracciones, _ = PuntoVenta.objects.get_or_create(
            nombre="Atracciones",
            defaults={
                "tipo": "ATRACCIONES",
                "estado": True
            }
        )

        tienda, _ = PuntoVenta.objects.get_or_create(
            nombre="Tienda",
            defaults={
                "tipo": "TIENDA",
                "estado": True
            }
        )

        # Crear los menus de atracciones y tienda.

        Menu.objects.get_or_create(
            nombre="Entradas y tickets",
            punto_venta=atracciones,
            defaults={
                "descripcion": "Entradas para las atracciones del parque.",
                "estado": True
            }
        )

        Menu.objects.get_or_create(
            nombre="Catalogo de tienda",
            punto_venta=tienda,
            defaults={
                "descripcion": "Productos y recuerdos del Parque Safari.",
                "estado": True
            }
        )

        # Crear las categorias de atracciones y tienda.

        categorias_adicionales = {
            "Entradas y tickets": "Entradas para las atracciones.",
            "Peluches": "Peluches de animales del parque.",
            "Souvenirs": "Recuerdos del Parque Safari.",
            "Accesorios": "Accesorios y articulos de regalo."
        }

        for nombre, descripcion in categorias_adicionales.items():

            Categoria.objects.get_or_create(
                nombre=nombre,
                tipo="ATRACCIONES" if nombre == "Entradas y tickets" else "TIENDA",
                defaults={
                    "descripcion": descripcion,
                    "estado": True
                }
            )

        # Cargar los menus y productos del restaurante.

        for grupo in CATALOG:

            menu_nombre = grupo["menu"]

            if menu_nombre not in menus_cache:

                menu, _ = Menu.objects.get_or_create(
                    nombre=menu_nombre,
                    punto_venta=restaurante,
                    defaults={
                        "descripcion": grupo["menu_descripcion"],
                        "estado": True
                    }
                )

                menus_cache[menu_nombre] = menu

            menu = menus_cache[menu_nombre]

            # Crear o recuperar la categoria.

            categoria_nombre = grupo["categoria"]

            if categoria_nombre not in categorias_cache:

                categoria, _ = Categoria.objects.get_or_create(
                    nombre=categoria_nombre,
                    tipo="RESTAURANTE",
                    defaults={
                        "descripcion": grupo["categoria_descripcion"],
                        "estado": True
                    }
                )

                categorias_cache[categoria_nombre] = categoria

            categoria = categorias_cache[categoria_nombre]

            # Crear o recuperar los productos.

            for nombre, descripcion, precio, imagen in grupo["productos"]:

                producto, creado = Producto.objects.get_or_create(
                    nombre=nombre,
                    categoria=categoria,
                    eliminado=False,
                    defaults={
                        "descripcion": descripcion,
                        "precio": precio,
                        "imagen": "/imagenes/restaurante/" + imagen.split("~")[0] + ".webp",
                        "requiere_preparacion": categoria_nombre not in ("Bebidas",) or nombre == "Jugos naturales",
                        "estado": True,
                    },
                )

                if creado:

                    creados += 1

                elif actualizar:

                    producto.descripcion = descripcion
                    producto.precio = precio
                    producto.imagen = "/imagenes/restaurante/" + imagen.split("~")[0] + ".webp"
                    producto.estado = True

                    producto.save(
                        update_fields=[
                            "descripcion",
                            "precio",
                            "imagen",
                            "estado"
                        ]
                    )

                    actualizados += 1

                else:

                    existentes += 1

                # Asociar el producto al menu correspondiente.

                _, relacion_creada = MenuProducto.objects.get_or_create(
                    menu=menu,
                    producto=producto
                )

                if relacion_creada:

                    relaciones += 1

        # Mostrar resultados.

        self.stdout.write(
            self.style.SUCCESS(
                "Catalogo del Parque Safari procesado correctamente."
            )
        )

        self.stdout.write(f"Productos creados: {creados}")

        self.stdout.write(
            f"Productos actualizados: {actualizados}"
        )

        self.stdout.write(
            f"Productos existentes sin cambios: {existentes}"
        )

        self.stdout.write(
            f"Nuevas asociaciones a menus: {relaciones}"
        )

        self.stdout.write("\nPuntos de venta:")

        for punto in PuntoVenta.objects.all().order_by("nombre"):

            self.stdout.write(f"- {punto.nombre}")

            menus = Menu.objects.filter(
                punto_venta=punto
            ).order_by("nombre")

            for menu in menus:

                self.stdout.write(f"    - {menu.nombre}")

        self.stdout.write(
            self.style.WARNING(
                "\nLas fotografias requieren conexion a Internet."
            )
        )