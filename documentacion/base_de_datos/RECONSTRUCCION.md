# Reconstruccion de la base de datos - Plan B

El proyecto utiliza MySQL como motor principal.

## Instrucciones

1. Crear una base de datos MySQL vacia.
2. Configurar el archivo .env.
3. Instalar las dependencias de requirements.txt.
4. Ejecutar: python manage.py migrate
5. Ejecutar: python manage.py loaddata fixtures/plan_b_inicial.json
6. Crear un administrador y asignarle su rol.

## Contenido del respaldo

- 35 tablas generadas mediante migraciones.
- 4 roles.
- 3 puntos de venta.
- 10 categorias.
- 4 atracciones.
- 42 productos con precios e imagenes.
- 4 menus.
- 42 asociaciones de productos a menus.
- 56 mesas.

Total: 165 registros iniciales.

Restauracion comprobada exitosamente en SQLite
el 9 de diciembre de 2026.

No contiene usuarios, contrasenas, sesiones ni ventas.
La restauracion en MySQL queda pendiente de verificar.
Las fotografias requieren conexion a Internet.
