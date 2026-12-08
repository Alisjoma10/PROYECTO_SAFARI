from django.db import migrations, models
import django.db.models.deletion


def asociar_ventas(apps, schema_editor):
    Venta = apps.get_model('ventas', 'Venta')
    Caja = apps.get_model('operaciones', 'Caja')
    alias = schema_editor.connection.alias
    for caja in Caja.objects.using(alias).all().iterator():
        Venta.objects.using(alias).filter(asignacion__jornada_id=caja.jornada_id, caja__isnull=True).update(caja_id=caja.pk)


class Migration(migrations.Migration):
    # Antes de permitir varias cajas por jornada, asociar ventas antiguas.
    dependencies = [('ventas', '0002_control_operaciones'), ('operaciones', '0006_cajas_por_jornada')]
    operations = [
        migrations.AddField(model_name='venta', name='caja', field=models.ForeignKey(blank=True, db_column='id_caja', null=True, on_delete=django.db.models.deletion.PROTECT, to='operaciones.caja')),
        migrations.RunPython(asociar_ventas, migrations.RunPython.noop),
    ]
