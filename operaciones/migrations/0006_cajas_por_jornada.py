from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):
    dependencies = [('operaciones', '0005_pos_ampliables')]
    operations = [
        migrations.AlterField(
            model_name='caja', name='jornada',
            field=models.ForeignKey(db_column='id_jornada', on_delete=django.db.models.deletion.PROTECT, to='operaciones.jornada'),
        ),
    ]
