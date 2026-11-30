from usuarios.models import UsuarioRol


def tiene_rol(usuario, nombre_rol):
    if not usuario.is_authenticated:
        return False

    if not usuario.is_active:
        return False

    return UsuarioRol.objects.filter(
        usuario=usuario,
        rol__nombre=nombre_rol
    ).exists()
