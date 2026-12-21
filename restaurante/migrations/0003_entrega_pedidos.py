from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [('restaurante', '0002_initial')]
    operations = [
        migrations.AddField(model_name='pedido', name='codigo_operacion', field=models.UUIDField(null=True, blank=True, unique=True)),
        migrations.AddField(model_name='pedido', name='fecha_entrega', field=models.DateTimeField(null=True, blank=True)),
        migrations.AddField(model_name='detallepedido', name='precio_unitario', field=models.PositiveIntegerField(default=0)),
    ]
