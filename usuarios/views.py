

from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect
from django.views.decorators.http import require_POST
from usuarios.models import UsuarioRol


def iniciar_sesion(request):
    if request.method == 'POST':
        correo = request.POST.get('correo', '').strip()
        contrasena = request.POST.get('contrasena', '')

        if not correo or not contrasena:
            return render(request, 'usuarios/login.html', {
                'error': 'Debe ingresar el correo y la contraseña.',
                'correo': correo
            })

        usuario = authenticate(
            request,
            correo=correo,
            password=contrasena
        )

        if usuario is None:
            return render(request, 'usuarios/login.html', {
                'error': 'Correo o contraseña incorrectos.',
                'correo': correo
            })

        asignaciones = UsuarioRol.objects.filter(usuario=usuario)

        if asignaciones.count() != 1:
            return render(request, 'usuarios/login.html', {
                'error': 'El usuario debe tener un único rol asignado.',
                'correo': correo
            })

        login(request, usuario)
        return redirect('inicio_pos')

    return render(request, 'usuarios/login.html')


@login_required(login_url='iniciar_sesion')
def inicio_pos(request):
    asignaciones = UsuarioRol.objects.filter(
        usuario=request.user
    ).select_related('rol')

    if not request.user.is_active or asignaciones.count() != 1:
        logout(request)
        return redirect('iniciar_sesion')

    rol = asignaciones.first().rol.nombre

    destinos = {
        'ADMINISTRADOR': 'panel_administrador',
        'CAJERO': 'panel_cajero',
        'MESERO': 'panel_mesero',
        'COCINA': 'panel_cocina',
    }

    destino = destinos.get(rol)

    if destino:
        return redirect(destino)

    logout(request)
    return redirect('iniciar_sesion')


def mostrar_panel(request, rol_requerido, titulo):
    asignaciones = UsuarioRol.objects.filter(
        usuario=request.user
    ).select_related('rol')

    if not request.user.is_active or asignaciones.count() != 1:
        logout(request)
        return redirect('iniciar_sesion')

    rol_actual = asignaciones.first().rol.nombre

    if rol_actual != rol_requerido:
        return redirect('inicio_pos')

    return render(request, 'usuarios/inicio.html', {
        'roles': [rol_actual],
        'panel': titulo
    })


@login_required(login_url='iniciar_sesion')
def panel_administrador(request):
    return mostrar_panel(request, 'ADMINISTRADOR', 'Administrador')


@login_required(login_url='iniciar_sesion')
def panel_cajero(request):
    return mostrar_panel(request, 'CAJERO', 'Cajero')


@login_required(login_url='iniciar_sesion')
def panel_mesero(request):
    return mostrar_panel(request, 'MESERO', 'Mesero')


@require_POST
def cerrar_sesion(request):
    logout(request)
    return redirect('iniciar_sesion')


@login_required(login_url='iniciar_sesion')
def panel_cocina(request):
    return mostrar_panel(request, 'COCINA', 'Cocina')
