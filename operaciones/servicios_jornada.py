from datetime import datetime, time
from zoneinfo import ZoneInfo

from django.db import transaction
from django.utils import timezone
from usuarios.permisos import obtener_rol

from operaciones.models import (
    JornadaGeneral,
    Jornada,
    Caja,
    AsignacionPuntoVenta,
)


ZONA_CHILE = ZoneInfo('America/Santiago')


def fecha_local():
    return timezone.localtime(
        timezone.now(), ZONA_CHILE
    ).date()


def hora_cierre(fecha):
    return datetime.combine(
        fecha,
        time(23, 59),
        tzinfo=ZONA_CHILE
    )


def cerrar_jornadas_vencidas():

    identificadores = list(
        JornadaGeneral.objects.filter(
            estado='ACTIVA',
            fecha__lte=fecha_local()
        ).values_list('pk', flat=True)
    )

    cerradas = 0

    for identificador in identificadores:

        with transaction.atomic():

            general = JornadaGeneral.objects.select_for_update().get(
                pk=identificador
            )

            limite = hora_cierre(general.fecha)

            if general.estado != 'ACTIVA':
                continue

            if timezone.now() < limite:
                continue

            Caja.objects.filter(
                jornada__jornada_general=general,
                estado='ABIERTA'
            ).update(
                estado='CERRADA',
                fecha_cierre=limite,
                tipo_cierre='AUTOMATICO'
            )

            AsignacionPuntoVenta.objects.filter(
                jornada__jornada_general=general,
                estado='ACTIVA'
            ).update(
                estado='FINALIZADA',
                fecha_fin=limite
            )

            Jornada.objects.filter(
                jornada_general=general,
                estado='ACTIVA'
            ).update(
                estado='CERRADA',
                fecha_fin=limite
            )

            general.estado = 'CERRADA'
            general.fecha_fin = limite
            general.save(
                update_fields=['estado', 'fecha_fin']
            )

            cerradas += 1

    return cerradas


def bloquear_jornada_general(crear=False):

    fecha = fecha_local()

    if timezone.now() >= hora_cierre(fecha):
        return None

    consulta = JornadaGeneral.objects.select_for_update()

    if crear:

        general, _ = consulta.get_or_create(
            fecha=fecha
        )

    else:

        general = consulta.filter(
            fecha=fecha
        ).first()

    if not general:
        return None

    if general.estado != 'ACTIVA':
        if not crear:
            return None
        general.estado = 'ACTIVA'
        general.fecha_fin = None
        general.save(update_fields=['estado', 'fecha_fin'])

    if timezone.now() >= hora_cierre(general.fecha):
        return None

    return general


def iniciar_dia():
    cerrar_jornadas_vencidas()
    with transaction.atomic():
        return bloquear_jornada_general(crear=True)


def incorporar_cajero(usuario):
    cerrar_jornadas_vencidas()

    with transaction.atomic():
        general = bloquear_jornada_general(crear=True)
        if general is None:
            return None

        jornada, _ = Jornada.objects.get_or_create(
            jornada_general=general, usuario=usuario
        )
        # Recuperar jornadas individuales cerradas por el comportamiento anterior.
        if jornada.estado == 'CERRADA':
            jornada.estado = 'ACTIVA'
            jornada.fecha_fin = None
            jornada.save(update_fields=['estado', 'fecha_fin'])

        if not AsignacionPuntoVenta.objects.filter(jornada=jornada, estado='ACTIVA').exists():
            # Mantener el ultimo POS asignado hasta que administracion lo cambie.
            anterior = AsignacionPuntoVenta.objects.filter(
                jornada__usuario=usuario
            ).order_by('-fecha_inicio', '-pk').first()
            rol = obtener_rol(usuario)
            if (anterior and anterior.punto_venta.estado
                    and (rol != 'MESERO' or anterior.punto_venta.tipo == 'RESTAURANTE')):
                AsignacionPuntoVenta.objects.create(jornada=jornada, punto_venta=anterior.punto_venta)

        return jornada
