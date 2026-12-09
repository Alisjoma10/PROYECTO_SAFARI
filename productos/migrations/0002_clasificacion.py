from django.db import migrations, models


def clasificar(apps, schema_editor):
    Categoria = apps.get_model('productos', 'Categoria')
    Producto = apps.get_model('productos', 'Producto')
    MenuProducto = apps.get_model('productos', 'MenuProducto')
    for categoria in Categoria.objects.all():
        tipos = set(MenuProducto.objects.filter(producto__categoria=categoria).values_list('menu__punto_venta__tipo', flat=True))
        if len(tipos) > 1:
            raise ValueError('La categoria %s mezcla tipos de POS. Corrija sus menus antes de migrar.' % categoria.nombre)
        if tipos:
            categoria.tipo = tipos.pop()
        elif categoria.nombre == 'Entradas y tickets':
            categoria.tipo = 'ATRACCIONES'
        elif categoria.nombre in ('Peluches', 'Souvenirs', 'Accesorios', 'Recuerdos'):
            categoria.tipo = 'TIENDA'
        else:
            categoria.tipo = 'RESTAURANTE'
        categoria.save(update_fields=['tipo'])
    Producto.objects.filter(categoria__tipo='RESTAURANTE').exclude(categoria__nombre='Bebidas').update(requiere_preparacion=True)
    Producto.objects.filter(categoria__tipo='RESTAURANTE', nombre='Jugos naturales').update(requiere_preparacion=True)


class Migration(migrations.Migration):
    dependencies = [('productos', '0001_initial'), ('operaciones', '0005_pos_ampliables')]
    operations = [
        migrations.AddField(model_name='categoria',name='tipo',field=models.CharField(max_length=50,choices=[('RESTAURANTE', 'Restaurante'),('COMIDA_RAPIDA', 'Comida rapida'),('ATRACCIONES', 'Atracciones'),('TIENDA', 'Tienda')],default='RESTAURANTE'),preserve_default=False),
        migrations.AddField(model_name='producto', name='requiere_preparacion', field=models.BooleanField(default=False)),
        migrations.RunPython(clasificar, migrations.RunPython.noop),
        migrations.AddConstraint(model_name='categoria',constraint=models.CheckConstraint(condition=models.Q(tipo__in=['RESTAURANTE','COMIDA_RAPIDA','ATRACCIONES','TIENDA']),name='ck_categoria_tipo_valido')),    ]
