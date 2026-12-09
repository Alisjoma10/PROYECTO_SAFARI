from django.db import transaction
from django.utils import timezone
from django.core.exceptions import ValidationError

from rest_framework import serializers
from rest_framework.decorators import (
    api_view,
    authentication_classes,
    permission_classes
)
from rest_framework.authentication import SessionAuthentication
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from usuarios.models import Usuario
from usuarios.permisos import obtener_rol
from ventas.resumen import resumen_caja

from operaciones.models import (
    JornadaGeneral,
    Jornada,
    Caja, MovimientoCaja,
    PuntoVenta,
    
    AsignacionPuntoVenta,
)

from operaciones.servicios_jornada import (
    fecha_local,
    hora_cierre,
    bloquear_jornada_general, incorporar_cajero,
)


class OperacionSerializer(serializers.Serializer):

    accion = serializers.ChoiceField(
        choices=[
            'iniciar',
            'asignar',
            'seleccionar_pos',
            'ingresar',
            'abrir',
            'cerrar', 'retiro', 'ingreso',
        ]
    )

    usuario_id = serializers.IntegerField(
        required=False,
        min_value=1
    )

    punto_id = serializers.IntegerField(
        required=False,
        min_value=1
    )

    descripcion = serializers.CharField(max_length=255, required=False, allow_blank=True)

    monto = serializers.JSONField(
        required=False
    )

    def validate_monto(self, valor):

        if (
            type(valor) is not int
            or valor < 0
            or valor > 2147483647
        ):
            raise serializers.ValidationError(
                'El monto debe ser un número entero válido.'
            )

        return valor


def datos_jornada(jornada):

    if jornada is None:
        return None

    cajas = Caja.objects.filter(jornada=jornada)
    caja = cajas.filter(estado='ABIERTA').first()
    if caja is None:
        caja = cajas.order_by('-fecha_apertura', '-pk').first()

    asignacion = AsignacionPuntoVenta.objects.filter(
        jornada=jornada,
        estado='ACTIVA'
    ).select_related(
        'punto_venta'
    ).first()

    return {
        'id': jornada.pk,
        'estado': jornada.estado,
        'cajas_cerradas': cajas.filter(estado='CERRADA').count(),
        'fecha_inicio': jornada.fecha_inicio,
        'fecha_fin': jornada.fecha_fin,

        'punto_venta': {
            'id': asignacion.punto_venta_id,
            'nombre': asignacion.punto_venta.nombre,
            'tipo': asignacion.punto_venta.tipo,
        } if asignacion and asignacion.punto_venta.estado else None,

        'caja': {
            'id': caja.pk,
            'estado': caja.estado,
            'monto_inicial': caja.monto_inicial,
            'monto_final': caja.monto_final,
            'fecha_apertura': caja.fecha_apertura,
            'fecha_cierre': caja.fecha_cierre,
            'tipo_cierre': caja.tipo_cierre,
            **resumen_caja(caja),
        } if caja else None,
    }


def datos_panel(usuario, rol):

    general = JornadaGeneral.objects.filter(
        fecha=fecha_local()
    ).first()

    resultado = {
        'jornada_general': {
            'id': general.pk,
            'fecha': general.fecha,
            'estado': general.estado,
            'fecha_inicio': general.fecha_inicio,
            'fecha_fin': general.fecha_fin,
        } if general else None,
    }

    if rol == 'ADMINISTRADOR':

        cajeros = Usuario.objects.filter(
            is_active=True,
            usuariorol__rol__nombre__in=['CAJERO', 'MESERO', 'ADMINISTRADOR']
        ).distinct().order_by('nombre')

        resultado['cajeros'] = [
            {
                'id': cajero.pk,
                'nombre': cajero.nombre,
                'rol': obtener_rol(cajero),
                'jornada': datos_jornada(
                    Jornada.objects.filter(
                        jornada_general=general,
                        usuario=cajero
                    ).first()
                ) if general else None,
            }
            for cajero in cajeros
        ]

    if rol in ('CAJERO', 'ADMINISTRADOR'):

        resultado['puntos_venta'] = [
            {
                'id': punto.pk,
                'nombre': punto.nombre,
                'tipo': punto.tipo,
            }
            for punto in PuntoVenta.objects.filter(
                estado=True
            ).order_by('nombre')
        ]

    if rol in ('CAJERO', 'ADMINISTRADOR'):

        resultado['mi_jornada'] = datos_jornada(
            Jornada.objects.filter(
                jornada_general=general,
                usuario=usuario
            ).first()
        ) if general else None

    return resultado


@transaction.atomic
def ejecutar_operacion(usuario, rol, datos):

    accion = datos['accion']

    general = bloquear_jornada_general(
        crear=True
    )

    if general is None:
        raise ValidationError(
            'No existe una jornada general activa.'
        )

    if accion == 'iniciar':
        return

   
    if accion in ('asignar', 'seleccionar_pos'):

        if accion == 'seleccionar_pos':
            cajero = usuario
        else:
            cajero = Usuario.objects.filter(
                pk=datos.get('usuario_id'),
                is_active=True
            ).first()

        if cajero is None:
            raise ValidationError(
                'Debes seleccionar un trabajador válido.'
            )

        rol_cajero = obtener_rol(cajero)

        if rol_cajero not in ('CAJERO', 'MESERO'):
            raise ValidationError(
                'Solo se pueden asignar puntos de venta a cajeros y meseros.'
            )

        punto = PuntoVenta.objects.filter(
            pk=datos.get('punto_id'),
            estado=True
        ).first()

        if punto is None:
            raise ValidationError(
                'El punto de venta no está disponible.'
            )

        if rol_cajero == 'MESERO' and punto.tipo != 'RESTAURANTE':
            raise ValidationError(
                'El mesero solo puede ser asignado a un restaurante.'
            )

        jornada, _ = Jornada.objects.get_or_create(
            jornada_general=general,
            usuario=cajero
        )

        if jornada.estado != 'ACTIVA':
            jornada.estado = 'ACTIVA'
            jornada.fecha_fin = None
            jornada.save(
                update_fields=['estado', 'fecha_fin']
            )

        asignaciones = AsignacionPuntoVenta.objects.filter(
            jornada=jornada,
            estado='ACTIVA'
        )

        if (
            asignaciones.count() == 1
            and asignaciones.filter(punto_venta=punto).exists()
        ):
            return

        if rol_cajero == 'CAJERO' and Caja.objects.filter(
            jornada=jornada,
            estado='ABIERTA'
        ).exists():
            raise ValidationError(
                'Debes cerrar tu caja antes de cambiar de punto de venta.'
            )

        asignaciones.update(
            estado='FINALIZADA',
            fecha_fin=timezone.now()
        )

        AsignacionPuntoVenta.objects.create(
            jornada=jornada,
            punto_venta=punto
        )

        return


    jornada, _ = Jornada.objects.get_or_create(
        jornada_general=general,
        usuario=usuario
    )

    if accion == 'ingresar':
        return

    if jornada.estado != 'ACTIVA':
        raise ValidationError(
            'Tu jornada ya se encuentra cerrada.'
        )

    caja = Caja.objects.filter(jornada=jornada, estado='ABIERTA').first()

    if accion == 'abrir':

        if caja is not None:
            raise ValidationError(
                'Ya tienes una caja abierta.'
            )

        if not AsignacionPuntoVenta.objects.filter(
            jornada=jornada,
            estado='ACTIVA',
            punto_venta__estado=True
        ).exists():

            raise ValidationError(
                'Selecciona un punto de venta antes de abrir tu caja.'
            )

        if 'monto' not in datos:
            raise ValidationError(
                'Debes ingresar el monto inicial.'
            )

        Caja.objects.create(
            jornada=jornada,
            monto_inicial=datos['monto']
        )

    elif accion in ('retiro', 'ingreso'):
        if not caja or caja.estado != 'ABIERTA':
            raise ValidationError('Debes tener una caja abierta.')
        monto = datos.get('monto', 0)
        if monto <= 0 or not datos.get('descripcion'):
            raise ValidationError('Ingresa monto positivo y motivo.')
        if accion == 'retiro' and monto > resumen_caja(caja)['efectivo_esperado']:
            raise ValidationError('El retiro supera el efectivo esperado.')
        MovimientoCaja.objects.create(caja=caja, monto=monto, descripcion=datos['descripcion'], tipo_movimiento=accion.upper())

    elif accion == 'cerrar':

        if caja is None or caja.estado != 'ABIERTA':
            raise ValidationError(
                'No tienes una caja abierta.'
            )

        ahora = timezone.now()

        if ahora >= hora_cierre(general.fecha):
            raise ValidationError(
                'El horario de cierre diario ha finalizado.'
            )

        if 'monto' not in datos:
            raise ValidationError('Ingresa el efectivo contado para cerrar manualmente.')
        caja.monto_final = datos['monto']
        caja.estado = 'CERRADA'
        caja.tipo_cierre = 'MANUAL'
        caja.fecha_cierre = ahora

        caja.save()



@api_view(['GET', 'POST'])
@authentication_classes([SessionAuthentication])
@permission_classes([IsAuthenticated])
def jornadas_api(request):

    rol = obtener_rol(request.user)

    if rol not in ('ADMINISTRADOR', 'CAJERO'):
        return Response({
            'error': 'No tienes permisos para acceder.'
        }, status=403)

    incorporar_cajero(request.user)

    if request.method == 'GET':

        return Response(
            datos_panel(request.user, rol)
        )

    serializer = OperacionSerializer(data=request.data)

    if not serializer.is_valid():
        return Response({
            'error': str(serializer.errors)
        }, status=400)

    datos = serializer.validated_data

    acciones = {
        'ADMINISTRADOR': ['iniciar', 'asignar'],
        'CAJERO': ['seleccionar_pos', 'ingresar', 'abrir', 'cerrar', 'retiro', 'ingreso'],
    }

    if datos['accion'] not in acciones[rol]:
        return Response({
            'error': 'No tienes permiso para esta operación.'
        }, status=403)

    if datos['accion'] == 'seleccionar_pos' and datos.get('usuario_id', request.user.pk) != request.user.pk:
        return Response({'error': 'Solo puedes cambiar tu propio POS.'}, status=403)

    try:

        ejecutar_operacion(
            request.user,
            rol,
            datos
        )

    except ValidationError as error:

        return Response({
            'error': ' '.join(error.messages)
        }, status=400)

    return Response(
        datos_panel(request.user, rol)
    )
