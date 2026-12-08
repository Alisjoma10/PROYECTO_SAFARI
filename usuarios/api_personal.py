from django.db import transaction, IntegrityError
from django.shortcuts import get_object_or_404
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError

from rest_framework import serializers
from rest_framework.decorators import (
    api_view,
    authentication_classes,
    permission_classes
)
from rest_framework.authentication import SessionAuthentication
from rest_framework.permissions import IsAuthenticated, BasePermission
from rest_framework.response import Response

from usuarios.models import Usuario, Rol, UsuarioRol, Trabajador
from usuarios.permisos import tiene_rol, obtener_rol
from usuarios.validar_rut import validar_rut
from operaciones.models import Caja, AsignacionPuntoVenta


ROLES = {
    'ADMINISTRADOR': 'Administración del sistema',
    'CAJERO': 'Ventas y operaciones de caja',
    'MESERO': 'Atención de mesas y pedidos',
    'COCINA': 'Preparación de pedidos',
}


class EsAdministrador(BasePermission):

    def has_permission(self, request, view):
        return tiene_rol(
            request.user,
            'ADMINISTRADOR'
        )


class TrabajadorSerializer(serializers.Serializer):

    nombre = serializers.CharField(max_length=150)
    identificacion = serializers.CharField(max_length=12)
    correo = serializers.EmailField(max_length=254)
    rol = serializers.ChoiceField(choices=list(ROLES))
    estado = serializers.BooleanField(default=True)

    contrasena = serializers.CharField(
        required=False,
        allow_blank=True,
        min_length=8,
        max_length=128,
        trim_whitespace=False,
        write_only=True
    )

    def validate_identificacion(self, valor):

        try:
            return validar_rut(valor)

        except ValidationError as error:
            raise serializers.ValidationError(error.messages)

    def validate_correo(self, valor):
        return valor.strip().lower()


class EstadoSerializer(serializers.Serializer):

    estado = serializers.BooleanField()


def datos_trabajador(trabajador):

    usuario = trabajador.usuario
    rol = None

    if usuario:
        asignaciones = list(usuario.usuariorol_set.all())

        if len(asignaciones) == 1:
            rol = asignaciones[0].rol.nombre

    return {
        'id': trabajador.pk,
        'nombre': trabajador.nombre,
        'identificacion': trabajador.identificacion,
        'correo': usuario.correo if usuario else '',
        'rol': rol,
        'estado': trabajador.estado,
        'tiene_cuenta': usuario is not None,
        'cuenta_protegida': bool(
            usuario and (
                usuario.is_superuser or usuario.is_staff
            )
        ),
    }


def respuesta_error(serializer):

    mensajes = []

    for campo, errores in serializer.errors.items():

        for error in errores:
            mensajes.append(f'{campo}: {error}')

    return Response({
        'error': ' '.join(mensajes)
    }, status=400)


def validar_cambio_estado(trabajador, estado, solicitante):

    usuario = trabajador.usuario

    if usuario is None:
        return

    if usuario.is_superuser or usuario.is_staff:
        raise ValidationError(
            'Esta cuenta técnica debe administrarse desde Django.'
        )

    if not estado:

        if usuario.pk == solicitante.pk:
            raise ValidationError(
                'No puedes deshabilitar tu propia cuenta.'
            )

        if AsignacionPuntoVenta.objects.filter(jornada__usuario=usuario, estado='ACTIVA').exists() and obtener_rol(usuario) == 'MESERO':
            raise ValidationError('El garzón tiene una asignación activa.')

        if Caja.objects.filter(
            jornada__usuario=usuario,
            estado='ABIERTA'
        ).exists():

            raise ValidationError(
                'El trabajador tiene una caja abierta.'
            )


def guardar_trabajador(datos, solicitante, trabajador=None):

    with transaction.atomic():

        if trabajador:
            trabajador = Trabajador.objects.select_for_update().get(
                pk=trabajador.pk
            )

            validar_cambio_estado(
                trabajador,
                datos['estado'],
                solicitante
            )

        rut = datos['identificacion']
        correo = datos['correo']
        nombre = datos['nombre']
        contrasena = datos.get('contrasena', '')

        existentes = Trabajador.objects.filter(
            identificacion=rut
        )

        if trabajador:
            existentes = existentes.exclude(
                pk=trabajador.pk
            )

        if existentes.exists():
            raise ValidationError('El RUT ya está registrado.')

        usuario = trabajador.usuario if trabajador else None

        correos = Usuario.objects.filter(
            correo__iexact=correo
        )

        if usuario:
            correos = correos.exclude(pk=usuario.pk)

        if correos.exists():
            raise ValidationError('El correo ya está registrado.')

        if usuario:

            asignaciones = list(
                UsuarioRol.objects.filter(
                    usuario=usuario
                ).select_related('rol')
            )

            if asignaciones:

                if (
                    len(asignaciones) != 1
                    or asignaciones[0].rol.nombre != datos['rol']
                ):
                    raise ValidationError(
                        'No se puede modificar el rol asignado.'
                    )

        else:

            if not contrasena:
                raise ValidationError(
                    'Debes ingresar una contraseña.'
                )

            usuario = Usuario(
                is_staff=False,
                is_superuser=False
            )

        usuario.nombre = nombre
        usuario.correo = correo
        usuario.is_active = datos['estado']

        if contrasena:
            validate_password(contrasena, usuario)
            usuario.set_password(contrasena)

        usuario.full_clean()
        usuario.save()

        rol, _ = Rol.objects.get_or_create(
            nombre=datos['rol'],
            defaults={
                'descripcion': ROLES[datos['rol']]
            }
        )

        UsuarioRol.objects.get_or_create(
            usuario=usuario,
            rol=rol
        )

        if trabajador is None:
            trabajador = Trabajador()

        trabajador.usuario = usuario
        trabajador.nombre = nombre
        trabajador.identificacion = rut
        trabajador.estado = datos['estado']

        trabajador.save()

        return trabajador


@api_view(['GET', 'POST'])
@authentication_classes([SessionAuthentication])
@permission_classes([IsAuthenticated, EsAdministrador])
def personal_api(request):

    if request.method == 'GET':

        trabajadores = Trabajador.objects.select_related(
            'usuario'
        ).prefetch_related(
            'usuario__usuariorol_set__rol'
        ).order_by('nombre')

        return Response([
            datos_trabajador(trabajador)
            for trabajador in trabajadores
        ])

    serializer = TrabajadorSerializer(data=request.data)

    if not serializer.is_valid():
        return respuesta_error(serializer)

    try:

        trabajador = guardar_trabajador(
            serializer.validated_data,
            request.user
        )

    except ValidationError as error:

        return Response({
            'error': ' '.join(error.messages)
        }, status=400)

    except IntegrityError:

        return Response({
            'error': 'Existe un registro duplicado o incompatible.'
        }, status=409)

    return Response(
        datos_trabajador(trabajador),
        status=201
    )


@api_view(['PUT', 'PATCH'])
@authentication_classes([SessionAuthentication])
@permission_classes([IsAuthenticated, EsAdministrador])
def personal_detalle_api(request, trabajador_id):

    trabajador = get_object_or_404(
        Trabajador,
        pk=trabajador_id
    )

    try:

        if request.method == 'PATCH':

            serializer = EstadoSerializer(data=request.data)

            if not serializer.is_valid():
                return respuesta_error(serializer)

            estado = serializer.validated_data['estado']

            with transaction.atomic():

                trabajador = Trabajador.objects.select_for_update().get(
                    pk=trabajador_id
                )

                validar_cambio_estado(
                    trabajador,
                    estado,
                    request.user
                )

                trabajador.estado = estado
                trabajador.save()

                if trabajador.usuario:
                    trabajador.usuario.is_active = estado
                    trabajador.usuario.save(
                        update_fields=['is_active']
                    )

        else:

            serializer = TrabajadorSerializer(
                data=request.data
            )

            if not serializer.is_valid():
                return respuesta_error(serializer)

            trabajador = guardar_trabajador(
                serializer.validated_data,
                request.user,
                trabajador
            )

    except ValidationError as error:

        return Response({
            'error': ' '.join(error.messages)
        }, status=400)

    except IntegrityError:

        return Response({
            'error': 'Existe un registro duplicado o incompatible.'
        }, status=409)

    return Response(datos_trabajador(trabajador))