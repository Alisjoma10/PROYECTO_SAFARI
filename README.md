# Sistema de puntos de venta — Parque Safari

## Descripción del proyecto

Este proyecto fue desarrollado como parte de nuestra formación académica en Informática. Consiste en un sistema de puntos de venta (POS) orientado a las actividades del Parque Safari de Rancagua, con el propósito de facilitar la atención, mantener un registro ordenado de las ventas y controlar los ingresos de cada caja durante la jornada.

La versión definitiva integra los avances de ambos integrantes del proyecto. Se considera un punto de venta de restaurante que reúne los menús Master Zoo y Mc Safari, uno de atracciones y uno de tienda. Los usuarios acceden únicamente a las funciones correspondientes al rol y al punto de venta que les asigna la administración.

## Funcionamiento del sistema

- **Administración:** gestión de trabajadores, usuarios, productos, menús, mesas y puntos de venta; asignaciones de personal, historial de cajas y reportes.
- **Cajero:** apertura y cierre de su caja individual, ventas del POS asignado, cobro de pedidos pendientes, medios de pago y consumos internos. No puede elegir ni cambiar su punto de venta por cuenta propia.
- **Garzón:** registro y seguimiento de pedidos, impresión de órdenes de preparación, confirmación de entrega y traslado de mesas sin perder las cuentas. La cocina recibe las órdenes impresas; no requiere una cuenta de usuario para confirmar pedidos.

Se mantienen los pagos en efectivo, débito, crédito y transferencia, incluidos los pagos combinados. Durante el cierre de caja el cajero declara primero el efectivo contado; después se muestra la cuadratura y se puede imprimir un resumen de 80 mm, también disponible en el historial. El efectivo esperado se calcula considerando el fondo inicial, el dinero recibido, el vuelto entregado y otros movimientos de caja registrados. Los pagos pendientes por consumo interno no se consideran efectivo hasta que se liquiden.

Las atracciones se administran desde Control de atracciones. La primera entrada registrada de cada atracción se considera general; las siguientes permiten definir tarifas diferenciadas y su requisito en la descripción. En caja se presenta una tarjeta por atracción con una fotografía compartida y, al elegir una tarifa diferenciada, el cajero confirma el requisito antes de agregarla. Esta confirmación no se guarda como un registro separado ni verifica documentalmente la edad del visitante.

El administrador puede desactivar o eliminar productos, atracciones y sus tarifas. Desactivar permite habilitar el registro nuevamente. Eliminar retira el registro de los catálogos y puntos de venta; si no existen pedidos, ventas ni tickets relacionados, se borra físicamente, y si existe historial, se conserva internamente mediante borrado lógico. Los comprobantes y las cuentas pendientes no se eliminan. Para evitar que una tarifa diferenciada pase a ser general por error, si aún existen otras entradas de una atracción se deben eliminar primero esas tarifas antes de eliminar su entrada general, o desactivar la general.

El catálogo inicial considera 38 productos de restaurante, 4 entradas de atracciones y 56 mesas. Las fotografías de los productos están incorporadas en los archivos del proyecto para evitar depender de su descarga durante la venta. Algunas fotos del catálogo original son ilustrativas o compartidas por varias presentaciones; conviene reemplazarlas por fotografías específicas cuando el parque las facilite. La tienda comienza sin productos, ya que su catálogo real debe ser informado por el parque. Los precios corresponden a los datos iniciales revisados durante el desarrollo y pueden actualizarse desde administración.

## Tecnologías utilizadas

| Tecnología | Uso |
| --- | --- |
| Python y Django | Desarrollo de las reglas de funcionamiento y manejo de datos. |
| Django REST Framework | Comunicación entre el servidor y las interfaces. |
| React, Vite, JavaScript, HTML y CSS | Interfaces adaptadas al uso de los puntos de venta. |
| MySQL | Base de datos principal del proyecto. |
| SQLite | Alternativa local para demostraciones y pruebas automatizadas. |
| Django Test y Playwright | Comprobación del funcionamiento del sistema. |
| Git y GitHub | Control de versiones y trabajo colaborativo. |

## Instalación y ejecución

Las siguientes instrucciones corresponden a Windows, utilizando PowerShell desde la carpeta que contiene `manage.py`. Se requiere Python 3.12 o 3.13 y Node.js 22.12 o superior con npm. Para la instalación principal se requiere además MySQL 8; no es obligatorio instalar MySQL Workbench.

### 1. Preparar el entorno

Descomprimir el proyecto y abrir su carpeta en Visual Studio Code. Desde una terminal:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
Copy-Item .env.example .env
python -c "import secrets; print(secrets.token_urlsafe(50))"
```

Copiar la clave generada en el campo `DJANGO_SECRET_KEY` del archivo `.env`. El archivo `.env` es privado y no se debe subir a GitHub. Si PowerShell bloquea la activación, usar `.\.venv\Scripts\python.exe` en lugar de `python` en los comandos siguientes.

### 2. Preparar la base de datos

Elegir **una** de las siguientes opciones.

**Opción A — MySQL (instalación principal).**

```powershell
python -m pip install -r requirements.txt
```

Crear una base de datos vacía llamada `pos_safari_definitivo` en MySQL y un usuario con permisos sobre esa base. Completar `.env` con los datos de conexión reales y la clave generada anteriormente:

```dotenv
DJANGO_SECRET_KEY=TU_CLAVE_GENERADA
DB_NAME=pos_safari_definitivo
DB_USER=TU_USUARIO_MYSQL
DB_PASSWORD=TU_CONTRASENA_MYSQL
DB_HOST=localhost
DB_PORT=3306
```

Luego ejecutar:

```powershell
python manage.py migrate
python manage.py loaddata safari_inicial
python manage.py createsuperuser
```

El archivo SQL de la carpeta `documentacion/base_de_datos` constituye una alternativa de reconstrucción del esquema y del catálogo sobre una base vacía. Si se utiliza dicho script en MySQL, no ejecutar nuevamente `loaddata safari_inicial`; ejecutar `migrate` para revisar las migraciones y `createsuperuser` para crear el usuario de administración.

**Opción B — SQLite (demostración local sin instalar MySQL).**

Mantener la clave secreta generada en `.env`. No es necesario rellenar los datos de conexión MySQL. Ejecutar:

```powershell
python -m pip install -r requirements-local.txt
python manage.py migrate --settings=config.settings_local
python manage.py loaddata safari_inicial --settings=config.settings_local
python manage.py createsuperuser --settings=config.settings_local
```

Esta opción crea una base de datos local persistente llamada `db.sqlite3`. No se recomienda para la operación simultánea de un parque real. La carga inicial de datos solo se debe realizar una vez en una base nueva, para no sobrescribir registros modificados durante el uso.

**Actualización de una instalación existente:** detener Django y React, respaldar la base de datos y ejecutar solamente `python manage.py migrate` (con `--settings=config.settings_local` si se usa SQLite). La migración añade el campo `eliminado` a las tablas `producto` y `atraccion`; no se vuelve a importar el SQL ni a cargar los datos iniciales.

### 3. Iniciar el sistema

Instalar las dependencias de React:

```powershell
npm.cmd --prefix frontend ci
```

En la primera terminal, con el entorno virtual activado, iniciar Django según la opción elegida:

```powershell
# MySQL
python manage.py runserver 8001
# SQLite (usar este en lugar del anterior)
python manage.py runserver 8001 --settings=config.settings_local
```

En otra terminal, desde la carpeta principal:

```powershell
npm.cmd --prefix frontend run dev
```

Ingresar a [http://localhost:8001/admin/](http://localhost:8001/admin/) con el correo y contraseña del superusuario creado. En la sección de usuarios, editarlo, seleccionar el rol `ADMINISTRADOR` (Roles del POS) y guardar. Luego acceder al POS en [http://localhost:5173/](http://localhost:5173/) con las mismas credenciales.

En el POS crear los usuarios correspondientes a cajeros y garzones. En «Jornadas y asignaciones», asignar al personal a su punto de venta antes de iniciar la operación. Cada cajero debe iniciar sesión y registrar su fondo de caja. Para probar todos los puntos se recomienda crear un cajero distinto para cada uno.

Para mantener activo el cierre automático de jornadas, abrir una tercera terminal:

```powershell
.\.venv\Scripts\Activate.ps1
# MySQL
python manage.py cerrar_jornadas --continuo
# SQLite (usar este en lugar del anterior)
python manage.py cerrar_jornadas --continuo --settings=config.settings_local
```

### 4. Repetir las pruebas automatizadas

Con el entorno virtual activado y las dependencias instaladas:

```powershell
python manage.py test ventas --settings=config.settings_pruebas -v 2
python -m pip install playwright
python -m playwright install chromium
npm.cmd --prefix frontend run build
python manage.py test pruebas_e2e --settings=config.settings_e2e -v 2
```

Las pruebas usan bases de datos temporales SQLite, sin alterar la base habitual. La prueba integral simula una jornada con distintos usuarios, pedidos, traslado de mesa, cobro, impresión, cierre de cajas y reportes; otra prueba verifica el catálogo, la venta combinada con productos precargados y la creación y venta de tarifas diferenciadas de atracciones. Las capturas quedan en `evidencias_e2e/`. También se incluyen pruebas de eliminación administrativa, archivo de registros con historial y protección de las tarifas diferenciadas. En la revisión se aprobaron 35 pruebas de Django y 3 pruebas de navegador, utilizando SQLite temporal.

## Documentación de la base de datos

En `documentacion/base_de_datos/` se encuentran el script SQL de reconstrucción, el diccionario de datos y los diagramas MER y relacional en formatos PNG y SVG. Las migraciones de Django constituyen la fuente del modelo de datos. El archivo SQL se generó desde el modelo y los datos iniciales, pero su restauración en un servidor MySQL deberá comprobarse en el entorno de destino. Si se requiere un archivo MWB, se puede generar en MySQL Workbench con Database → Reverse Engineer, seleccionando la base reconstruida, y guardar el modelo desde File → Save Model.

## Alcance

Este sistema fue desarrollado con fines académicos y está preparado para su revisión en un entorno local. Los medios de pago se registran en el sistema, pero no existe una conexión directa con entidades bancarias. Los comprobantes son internos y no corresponden a boletas electrónicas del SII. La impresión se ha comprobado en la vista de impresión del navegador; la validación con una impresora física y la puesta en marcha en el parque quedan pendientes. Antes de una instalación real se deberán revisar la seguridad de producción, los respaldos, la infraestructura, la concurrencia y los derechos de uso de las imágenes y marcas.

El desarrollo de este proyecto nos permitió aplicar los conocimientos adquiridos durante nuestra formación y comprender la relación entre el diseño de una base de datos, la programación y las necesidades de un entorno de trabajo real.
