from django.db import migrations, models
import django.db.models.deletion



def asociar_ventas(apps, schema_editor):
    Venta = apps.get_model('ventas', 'Venta')
    Caja = apps.get_model('operaciones', 'Caja')

    alias = schema_editor.connection.alias

    cajas_por_jornada = {}

    cajas = Caja.objects.using(alias).values_list(
        'id_caja',
        'jornada_id'
    )

    for id_caja, id_jornada in cajas.iterator():
        cajas_por_jornada.setdefault(id_jornada, []).append(id_caja)

    for id_jornada, ids_cajas in cajas_por_jornada.items():

        # Solo asociar automáticamente cuando existe una única caja
        # para esa jornada. Si hay varias, no podemos determinar
        # con seguridad a cuál pertenece cada venta.
        if len(ids_cajas) == 1:
            Venta.objects.using(alias).filter(
                asignacion__jornada_id=id_jornada,
                caja__isnull=True
            ).update(caja_id=ids_cajas[0])

class Migration(migrations.Migration):
    # Antes de permitir varias cajas por jornada, asociar ventas antiguas.
    dependencies = [('ventas', '0002_control_operaciones'), ('operaciones', '0006_cajas_por_jornada')]
    operations = [
        migrations.AddField(model_name='venta', name='caja', field=models.ForeignKey(blank=True, db_column='id_caja', null=True, on_delete=django.db.models.deletion.PROTECT, to='operaciones.caja')),
        migrations.RunPython(asociar_ventas, migrations.RunPython.noop),
    ]
