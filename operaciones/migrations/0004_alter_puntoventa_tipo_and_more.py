
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('operaciones', '0003_jornadageneral_caja_tipo_cierre_and_more'),
    ]

    operations = [
        migrations.AlterField(
            model_name='puntoventa',
            name='tipo',
            field=models.CharField(
                choices=[
                    ('RESTAURANTE', 'Restaurante'),
                    ('COMIDA_RAPIDA', 'Comida rápida'),
                    ('ATRACCIONES', 'Atracciones'),
                    ('TIENDA', 'Tienda'),
                ],
                max_length=50,
            ),
        ),
        migrations.AddConstraint(
            model_name='puntoventa',
            constraint=models.CheckConstraint(
                condition=models.Q(
                    tipo__in=[
                        'RESTAURANTE',
                        'COMIDA_RAPIDA',
                        'ATRACCIONES',
                        'TIENDA',
                    ]
                ),
                name='ck_punto_venta_valido',
            ),
        ),
    ]
