# Sistema POS Parque Safari — entrega final

Proyecto Integrado, Unidad 3. Brenda Orellana y Álvaro Jofré.

Sistema académico de puntos de venta con Django, Django REST Framework, React/Vite y MySQL. La configuración de demostración contiene los catálogos Master Zoo y Mc Safari, mesas y roles Administrador, Cajero y Garzón. El código también contempla otros tipos de POS y el perfil Cocina. La ejecución se realiza en un entorno local; no se certifica un despliegue en producción.

## Documentación de entrega

- [Informe final](documentacion/Informe_Final_Jofre_Orellana.docx)
- [Script de estructura MySQL (35 tablas)](documentacion/base_de_datos/Estructura_POS_Safari_Final.sql)
- [Respaldo de demostración sin datos privados](documentacion/base_de_datos/Respaldo_POS_Safari_Demo.sql)
- [Modelo MySQL Workbench](documentacion/base_de_datos/POS_SAFARI_REV_FINAL.mwb)
- [Diccionario de datos PDF](documentacion/base_de_datos/Diccionario_de_datos_POS_Parque_Safari.pdf) y [HTML](documentacion/base_de_datos/Diccionario_Safari_Final.html)
- [MER](documentacion/base_de_datos/MER_Safari_Final.svg) y [modelo relacional](documentacion/base_de_datos/Modelo_Relacional_Safari_Final.svg)

## Instalación local (Windows, PowerShell)

Requisitos: Python, Node.js/npm, MySQL Server 8.0 y un navegador. Abrir la carpeta que contiene `manage.py`.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

Completar `.env` con la clave generada y los datos de MySQL. No publicar este archivo.

### Base de datos

Para reproducir los catálogos y las mesas de la entrega, importar `documentacion/base_de_datos/Respaldo_POS_Safari_Demo.sql` en MySQL Workbench (File > Open SQL Script y ejecutar el script completo). Este archivo crea el esquema `pos_safari_demo`; utilizar únicamente una base vacía. Conserva la estructura y el historial de migraciones, los roles y el catálogo, pero excluye cuentas, contraseñas, sesiones, jornadas, cajas y pedidos de prueba. Las mesas se dejan disponibles. Configurar `DB_NAME=pos_safari_demo` en `.env`.

El archivo `Estructura_POS_Safari_Final.sql` se incluye como documentación del esquema; **no ejecutar ambos scripts sobre la misma base**. Como alternativa, crear una base vacía y aplicar las migraciones de Django en lugar de importar el SQL.

```powershell
python manage.py check
python manage.py migrate --plan
python manage.py createsuperuser
```

En el esquema de demostración no deberían quedar migraciones pendientes; si aparecen, revisar antes de aplicar. Si se eligió una base completamente vacía, ejecutar `python manage.py migrate` antes de crear el usuario y configurar los roles y catálogos.

### Iniciar el sistema

```powershell
npm.cmd --prefix frontend ci
```

Terminal Django (entorno virtual activo):

```powershell
python manage.py runserver 8001 --noreload
```

Terminal React:

```powershell
npm.cmd --prefix frontend run dev
```

Ingresar a http://localhost:8001/admin/ con el superusuario creado y editar su cuenta para asignar el rol ADMINISTRADOR en la sección Roles del POS. Después ingresar a http://localhost:5173/ y crear los trabajadores de demostración necesarios. Las contraseñas deben ser propias de la instalación.

Para ejecutar el servicio de cierre de jornadas, abrir otra terminal con el entorno virtual activo:

```powershell
python manage.py cerrar_jornadas --continuo
```

## Pruebas

El repositorio incluye archivos de pruebas de Django y Playwright. Consultar el apartado de pruebas del informe para sus evidencias. La configuración de pruebas usa SQLite temporal; no ejecutar pruebas contra una base de producción. Comandos disponibles:

```powershell
python manage.py test --settings=config.settings_pruebas -v 2
python -m pip install playwright
python -m playwright install chromium
npm.cmd --prefix frontend run build
python manage.py test pruebas_e2e --settings=config.settings_e2e -v 2
```

No se incluyen entornos virtuales, node_modules, credenciales ni historial Git dentro del ZIP. La entrega mantiene el código de la versión recibida; la documentación y el respaldo de demostración se prepararon para facilitar su revisión. Las pruebas deben repetirse en el entorno de destino.
