
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('operaciones', '0004_alter_puntoventa_tipo_and_more'),
    ]

    operations = [
        migrations.RemoveConstraint(
            model_name='puntoventa',
            name='ck_punto_venta_valido',
        ),
        migrations.AlterField(
            model_name='puntoventa',
            name='tipo',
            field=models.CharField(
                max_length=50,
                choices=[
                    ('RESTAURANTE', 'Restaurante'),
                    ('COMIDA_RAPIDA', 'Comida rapida'),
                    ('ATRACCIONES', 'Atracciones'),
                    ('TIENDA', 'Tienda'),
                ],
            ),
        ),
        migrations.AlterField(
            model_name='puntoventa',
            name='nombre',
            field=models.CharField(max_length=100, unique=True),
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
                name='ck_tipo_punto_venta_valido',
            ),
        ),
    ]

