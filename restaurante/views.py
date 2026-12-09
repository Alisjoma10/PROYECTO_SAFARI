
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required

from restaurante.models import Mesa
from operaciones.models import PuntoVenta
from usuarios.models import UsuarioRol


@login_required(login_url='iniciar_sesion')
def panel_mesero(request):

    asignaciones = UsuarioRol.objects.filter(
        usuario=request.user
    ).select_related('rol')

    if not request.user.is_active or asignaciones.count() != 1:
        return render(request, 'usuarios/login.html', {
            'error': 'No tienes un rol válido asignado.'
        })

    if asignaciones.first().rol.nombre != 'MESERO':
        return redirect('inicio_pos')

    master_zoo = PuntoVenta.objects.get(
        nombre='Master Zoo'
    )

    mesas = Mesa.objects.filter(
        punto_venta=master_zoo,
        habilitada=True
    ).order_by('identificador')

    contexto = {
        'mesas': mesas,
        'total_mesas': mesas.count(),
        'mesas_disponibles': mesas.filter(
            estado='DISPONIBLE'
        ).count(),
        'mesas_ocupadas': mesas.exclude(
            estado='DISPONIBLE'
        ).count(),
    }

    return render(
        request,
        'restaurante/mesero.html',
        contexto
    )
