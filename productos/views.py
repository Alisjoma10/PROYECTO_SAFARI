
from django.shortcuts import render
from django.contrib.auth.decorators import login_required

from productos.models import Producto, Categoria
from operaciones.models import PuntoVenta


@login_required(login_url='iniciar_sesion')
def lista_productos(request):

    productos = Producto.objects.filter(
        estado=True
    ).select_related(
        'categoria'
    ).prefetch_related(
        'menuproducto_set__menu__punto_venta'
    )

    # Filtro por nombre
    busqueda = request.GET.get('buscar', '').strip()

    if busqueda:
        productos = productos.filter(
            nombre__icontains=busqueda
        )

    # Filtro por categoría
    categoria_id = request.GET.get('categoria', '')

    if categoria_id:
        productos = productos.filter(
            categoria_id=categoria_id
        )

    # Filtro por punto de venta
    punto_id = request.GET.get('punto_venta', '')

    if punto_id:
        productos = productos.filter(
            menuproducto__menu__punto_venta_id=punto_id
        )

    productos = productos.distinct().order_by('nombre')

    context = {
        'productos': productos,
        'categorias': Categoria.objects.filter(estado=True),
        'puntos_venta': PuntoVenta.objects.filter(estado=True),
        'buscar': busqueda,
        'categoria_seleccionada': categoria_id,
        'punto_seleccionado': punto_id,
    }

    return render(
        request,
        'productos/lista_productos.html',
        context
    )
