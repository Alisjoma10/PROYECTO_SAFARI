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

        if not UsuarioRol.objects.filter(usuario=usuario).exists():
            return render(request, 'usuarios/login.html', {
                'error': 'El usuario no tiene roles asignados.',
                'correo': correo
            })


        login(request, usuario)

        return redirect('inicio_pos')

    return render(request, 'usuarios/login.html')

@login_required(login_url='iniciar_sesion')
def inicio_pos(request):

    roles = []

    asignaciones = UsuarioRol.objects.filter(
        usuario=request.user
    )

    for asignacion in asignaciones:
        roles.append(asignacion.rol.nombre)

    if not roles or not request.user.is_active:
        logout(request)
        return redirect('iniciar_sesion')

    return render(request, 'usuarios/inicio.html', {
        'roles': roles
    })

@require_POST
def cerrar_sesion(request):
    logout(request)
    return redirect('iniciar_sesion')
