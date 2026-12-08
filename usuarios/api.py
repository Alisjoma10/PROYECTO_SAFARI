import json

from django.contrib.auth import authenticate, login, logout
from django.http import JsonResponse
from django.middleware.csrf import get_token
from django.views.decorators.csrf import csrf_protect
from django.views.decorators.http import require_GET, require_POST
from django.views.decorators.cache import never_cache

from usuarios.permisos import obtener_rol
from operaciones.servicios_jornada import incorporar_cajero, iniciar_dia

ROLES_VALIDOS = (
    'ADMINISTRADOR',
    'CAJERO',
    'MESERO',
    'COCINA',
)


def datos_usuario(usuario):
    rol = obtener_rol(usuario)

    if rol not in ROLES_VALIDOS:
        return None

    return {
        'id': usuario.pk,
        'nombre': usuario.nombre,
        'correo': usuario.correo,
        'rol': rol,
    }


@require_GET
@never_cache
def sesion_api(request):
    return JsonResponse({
        'usuario': datos_usuario(request.user),
        'csrfToken': get_token(request),
    })


@require_POST
@csrf_protect
@never_cache
def login_api(request):

    try:
        datos = json.loads(request.body)

        correo = datos.get('correo', '')
        contrasena = datos.get('contrasena', '')
        if not isinstance(correo, str) or not isinstance(contrasena, str):
            raise ValueError()
        correo = correo.strip().lower()

    except (ValueError, AttributeError):
        return JsonResponse({
            'error': 'Datos incorrectos.'
        }, status=400)

    usuario = authenticate(
        request,
        username=correo,
        password=contrasena
    )

    if usuario is None:
        return JsonResponse({
            'error': 'Correo o contraseña incorrectos.'
        }, status=401)

    informacion = datos_usuario(usuario)

    if informacion is None:
        return JsonResponse({
            'error': 'El usuario no tiene un rol válido.'
        }, status=403)

    login(request, usuario)
    if informacion['rol'] in ('CAJERO', 'MESERO', 'ADMINISTRADOR'):
        incorporar_cajero(usuario)
    else:
        iniciar_dia()

    return JsonResponse({
        'usuario': informacion,
        'csrfToken': get_token(request),
    })


@require_POST
@csrf_protect
@never_cache
def logout_api(request):

    logout(request)

    return JsonResponse({
        'usuario': None,
        'csrfToken': get_token(request),
    })