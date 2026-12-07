import time

from django.core.management.base import BaseCommand
from django.db import close_old_connections

from operaciones.servicios_jornada import (
    cerrar_jornadas_vencidas
)


class Command(BaseCommand):

    help = 'Cierra las jornadas y cajas vencidas.'

    def add_arguments(self, parser):

        parser.add_argument(
            '--continuo',
            action='store_true'
        )

    def handle(self, *args, **options):

        continuo = options['continuo']

        try:

            while True:

                close_old_connections()

                cantidad = cerrar_jornadas_vencidas()

                if cantidad:
                    self.stdout.write(
                        self.style.SUCCESS(
                            f'Jornadas cerradas: {cantidad}'
                        )
                    )

                if not continuo:
                    break

                time.sleep(5)

        except KeyboardInterrupt:

            self.stdout.write(
                'Servicio de cierre detenido.'
            )