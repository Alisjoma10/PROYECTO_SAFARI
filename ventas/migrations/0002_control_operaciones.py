from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):
    dependencies = [('ventas', '0001_initial'), migrations.swappable_dependency(settings.AUTH_USER_MODEL)]
    operations = [
        migrations.AddField(model_name="venta", name="vuelto", field=models.PositiveIntegerField(default=0)),
        migrations.AddField(model_name='venta', name='codigo_operacion', field=models.UUIDField(null=True, blank=True, unique=True)),
        migrations.AddField(model_name='pago', name='codigo_operacion', field=models.UUIDField(null=True, blank=True, unique=True)),
        migrations.AddField(model_name='detalleventa', name='autorizado_por', field=models.ForeignKey(to=settings.AUTH_USER_MODEL, on_delete=django.db.models.deletion.PROTECT, null=True, blank=True, db_column='id_autorizador')),
    ]
