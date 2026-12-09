# Sistema de puntos de venta – Parque Safari

## Descripción del proyecto

Este proyecto fue desarrollado como parte de nuestra formación académica en Informática. Consiste en un sistema de puntos de venta (POS) orientado a las necesidades del Parque Safari de Rancagua, considerando las actividades que se realizan en el restaurante, las atracciones y la tienda.

El objetivo principal es facilitar el trabajo de los usuarios, disminuir los tiempos de atención y mantener un registro ordenado de las ventas y demás operaciones que se realizan durante la jornada. Para ello, se diseñó una interfaz adaptada al uso de pantallas táctiles y se establecieron distintos permisos según las funciones de cada trabajador.

## Funcionamiento del sistema

El sistema cuenta con cuatro perfiles de usuario: administrador, cajero, garzón y cocina. Cada uno tiene acceso a las funciones correspondientes a su labor.

Entre las principales funciones desarrolladas se encuentran:

- Administración de trabajadores, productos, categorías, menús, mesas y puntos de venta.
- Apertura y cierre de cajas, control de jornadas y cambio de punto de venta de los cajeros.
- Registro de ventas del restaurante, las atracciones y la tienda.
- Toma de pedidos, preparación en cocina, incorporación de nuevos consumos y traslado de mesas, conservando la cuenta del cliente.
- Registro de pagos en efectivo, débito, crédito y transferencia, permitiendo combinar medios de pago y calcular el vuelto.
- Aplicación de precios especiales previa autorización del administrador.
- Registro de consumos internos de los trabajadores y su posterior liquidación.
- Generación de comprobantes de venta, órdenes de preparación y tickets individuales de atracciones en formato de 80 mm.
- Consulta del historial de ventas, cuadratura de cajas y reportes administrativos.

## Tecnologías utilizadas

| Tecnología | Uso dentro del proyecto |
| --- | --- |
| Python y Django | Desarrollo de las funciones y reglas del sistema. |
| Django REST Framework | Comunicación entre Django y React. |
| React, Vite, JavaScript, HTML y CSS | Desarrollo de las interfaces de usuario. |
| MySQL | Almacenamiento de la información. |
| Django Test y Playwright | Pruebas de funcionamiento. |
| Git y GitHub | Control de versiones y trabajo en equipo. |

## Instalación y ejecución

Para ejecutar el proyecto de manera local se requiere tener instalado Python, Node.js con npm, MySQL y Git. Las instrucciones siguientes corresponden a Windows, utilizando PowerShell desde la carpeta del proyecto.

### 1. Obtener el proyecto

```powershell
git clone -b POS_SAFARI_FINAL https://github.com/Alisjoma10/PROYECTO_SAFARI.git
cd PROYECTO_SAFARI
```

### 2. Preparar el entorno de trabajo

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
```

Crear una base de datos vacía en MySQL y completar el archivo `.env` con los datos de conexión y una clave secreta de Django. Este archivo es de uso local y no debe publicarse en GitHub.

### 3. Preparar la base de datos

Si se comienza con una base de datos vacía, ejecutar:

```powershell
python manage.py migrate
python manage.py loaddata fixtures/plan_b_inicial.json
python manage.py createsuperuser
```

Estos comandos permiten preparar la base de datos, cargar los catálogos iniciales y crear un usuario para administrar el sistema. El catálogo de atracciones no incluye la entrada general al parque, ya que esta se gestiona mediante otro sistema de boletería.

Si se dispone del respaldo final de MySQL, se puede restaurar en lugar de volver a cargar los datos iniciales. En ese caso, configurar el archivo `.env` con la base restaurada y ejecutar `python manage.py migrate` para comprobar si existen migraciones pendientes.

### 4. Preparar React

```powershell
npm.cmd --prefix frontend ci
```

### 5. Iniciar el sistema

Abrir dos terminales desde la carpeta principal del proyecto.

En la primera terminal, con el entorno virtual activado, iniciar Django:

```powershell
python manage.py runserver 8001
```

En la segunda terminal, iniciar React:

```powershell
npm.cmd --prefix frontend run dev
```

Una vez iniciados ambos servicios, ingresar a http://localhost:5173/ desde el navegador.

En una instalación nueva, ingresar primero a http://localhost:8001/admin/ con el superusuario creado y asignarle el rol `ADMINISTRADOR` desde la sección de usuarios. Posteriormente, desde el POS, se podrán configurar los trabajadores, mesas y demás datos necesarios.

Para mantener activo el cierre automático de jornadas, ejecutar en una tercera terminal, con el entorno virtual activado:

```powershell
python manage.py cerrar_jornadas --continuo
```

## Pruebas realizadas

Durante el desarrollo se realizaron pruebas automatizadas para comprobar las principales funciones del sistema, tanto en Django como desde la interfaz de usuario.

Se aprobaron 22 pruebas de Django y una prueba integral con Playwright, en la que se simuló una jornada de trabajo, desde la apertura de caja hasta su cierre y la revisión de los reportes administrativos.

Para repetir las pruebas de Django:

```powershell
python manage.py test ventas --settings=config.settings_pruebas -v 2
```

Para repetir la prueba integral:

```powershell
python -m pip install playwright
python -m playwright install chromium
npm.cmd --prefix frontend run build
python manage.py test pruebas_e2e --settings=config.settings_e2e -v 2
```

Las pruebas utilizan una base de datos temporal, por lo que no modifican los registros de MySQL. Las capturas de la prueba integral se guardan en la carpeta `evidencias_e2e/`.

## Alcance del proyecto

El sistema fue desarrollado con fines académicos y está preparado para su ejecución en un entorno local. Los medios de pago se registran en el sistema, pero no existe una conexión directa con servicios bancarios. Los comprobantes generados son de uso interno y no corresponden a boletas electrónicas del SII.

La impresión de documentos se encuentra preparada para el formato térmico de 80 mm. La comprobación con una impresora física y la puesta en marcha en las instalaciones del parque quedan fuera de las pruebas realizadas en esta entrega.

El desarrollo de este proyecto nos permitió aplicar los conocimientos adquiridos durante nuestra formación, relacionando el diseño de bases de datos, la programación y el desarrollo de interfaces con las necesidades de un entorno de trabajo real.

## Respaldo de la base de datos - Plan B

La estructura de las 35 tablas se reconstruye mediante las migraciones de Django.

El archivo fixtures/plan_b_inicial.json contiene 165 registros iniciales:

- 4 roles.
- 3 puntos de venta.
- 10 categorias.
- 4 atracciones.
- 42 productos con precios e imagenes.
- 4 menus.
- 42 asociaciones de productos a menus.
- 56 mesas.

La restauracion fue comprobada exitosamente en SQLite el 9 de diciembre de 2026. La restauracion en MySQL queda pendiente de verificar.

El respaldo no contiene usuarios, contrasenas, sesiones ni ventas.

Consultar documentacion/base_de_datos/RECONSTRUCCION.md para mas informacion.