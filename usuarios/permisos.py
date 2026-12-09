from functools import wraps

from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied

from usuarios.models import UsuarioRol


def obtener_rol(usuario):
    if not usuario.is_authenticated or not usuario.is_active:
        return None

    roles = list(
        UsuarioRol.objects.filter(
            usuario=usuario
        ).values_list('rol__nombre', flat=True)[:2]
    )

    if len(roles) != 1:
        return None

    return roles[0]


def tiene_rol(usuario, nombre_rol):
    return obtener_rol(usuario) == nombre_rol


def requiere_rol(nombre_rol):
    def decorador(vista):

        @wraps(vista)
        @login_required(login_url='iniciar_sesion')
        def validar(request, *args, **kwargs):

            if not tiene_rol(request.user, nombre_rol):
                raise PermissionDenied

            return vista(request, *args, **kwargs)

        return validar

    return decorador