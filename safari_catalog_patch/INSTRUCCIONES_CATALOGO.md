# Catálogo oficial Parque Safari para Django

Este parche agrega el comando `cargar_catalogo_safari` a la aplicación `productos`.

## Qué incluye

- Carta Master Zoo: platos principales, acompañamientos, postres y bebidas.
- Carta Mc Safari: hamburguesas (opción sola y con papas), papas, nuggets, empanadas y combos.
- Categorías, puntos de venta y menús, reutilizando los modelos existentes.
- Fotografías enlazadas desde el CDN público de imágenes de parquesafari.cl.
- Precios en pesos chilenos como enteros CLP.

## Instalar

Extrae el contenido del ZIP en la raíz del proyecto Django, conservando las carpetas. El archivo nuevo debe quedar en:

`productos/management/commands/cargar_catalogo_safari.py`

## Ejecutar

Activa el entorno virtual y, desde la carpeta que contiene `manage.py`, ejecuta:

```powershell
python manage.py cargar_catalogo_safari
```

El comando es idempotente: no duplica productos ni relaciones de menú existentes. Por defecto, si un producto ya existe, conserva sus datos actuales.

Para actualizar precios, descripciones e imágenes de los productos que coincidan por nombre y categoría con los datos oficiales incluidos:

```powershell
python manage.py cargar_catalogo_safari --actualizar
```

Haz una copia de seguridad de `pos_safari` antes de cargar o actualizar datos. El comando puede crear los puntos de venta `Master Zoo` y `Mc Safari` si todavía no existen.

## Fuente y verificación

Datos consultados el 6 de diciembre de 2026 en:

- https://www.parquesafari.cl/blank-1 (Master Zoo)
- https://www.parquesafari.cl/blank-2 (Mc Safari / comida rápida)

Los nombres, descripciones, precios y disponibilidad pueden cambiar. El sitio oficial agrupa algunos productos por variedades y no publica precio individual por sabor/tamaño. Por eso se conservan como productos genéricos cuando corresponde (por ejemplo, bebida en lata, jugo natural, té o café). Confirmar con Parque Safari antes de usar el catálogo en producción.

Las imágenes se sirven desde `static.wixstatic.com`, CDN utilizado por la web oficial. Se necesita conexión a Internet. Para producción, conviene obtener autorización y alojar copias locales optimizadas.
