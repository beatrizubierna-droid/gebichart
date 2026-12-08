# GEBICHART

Aplicación Django 5.2 LTS para gestionar bienes culturales histórico-artísticos.
Python 3.12 o posterior, SQLite local para desarrollo e identidad GEBICHART 3.0.

## Manual de usuario

Consulta el [manual de usuario actualizado](docs/manual_usuario.md) o descarga su
[versión PDF](docs/manual_usuario.pdf). Incluye instrucciones de inventario, fotografías,
ubicaciones, movimientos, documentos, avisos de revisión, impresión y permisos.

## Funciones disponibles

- Acceso con usuarios y contraseñas locales, cierre de sesión protegido por CSRF.
- Inventario: listado paginado, búsqueda por código/título/autoría/ubicación y
  filtros por tipo y estado de conservación.
- Ficha de obra, alta y edición según los permisos de cada usuario.
- Código de inventario único, título y tipo obligatorios. Autoría, técnica,
  datación, dimensiones, ubicación, descripción y observaciones opcionales.
  La conservación parte de «Sin evaluar».
- Galería por obra: selección múltiple al crear/editar y subida adicional desde
  la ficha, apertura de originales y eliminación con confirmación.
- Catálogo de edificios, plantas y ubicaciones, con alta/edición y consulta
  de las obras asignadas a cada espacio.
- Listados imprimibles de obras, usuarios y ubicaciones, con los filtros aplicados
  y todos los resultados. Impresión o guardado en PDF desde el navegador.
- Historial de movimientos por obra y listado general con búsqueda y filtro por tipo.
- Administración Django de obras, ubicaciones, usuarios y grupos; consulta del historial.

La ubicación actual puede vincularse al catálogo. El texto libre anterior se
conserva como referencia. Los movimientos permiten documentar también destinos externos.
No se incluyen datos municipales ni conexiones MariaDB/Active Directory.

## Primera instalación

Abre `main` con **Code → Codespaces** o **Dev Containers: Reopen in Container**
una vez integrada la PR. Para probar cambios pendientes, selecciona su rama.
El contenedor ejecuta `scripts/setup.sh` automáticamente.

En la terminal del proyecto:

```bash
bash scripts/setup.sh
source .venv/bin/activate
python manage.py migrate
python manage.py crear_roles
python manage.py createsuperuser
bash scripts/dev.sh
```

Crea el superusuario interactivamente: no hay credenciales predeterminadas.
Abre `http://127.0.0.1:8000` o el puerto **8000** en **Ports** de Codespaces.
Mantén su visibilidad **Private**.

## Actualizar una instalación existente

En una copia de trabajo limpia, desde `main` después de integrar los cambios:

```bash
git pull --ff-only
bash scripts/dev.sh
```

El script crea el entorno virtual si falta, instala las dependencias actualizadas,
aplica las migraciones y prepara los
grupos y arranca Django. Conserva los datos de SQLite existentes; no borres
`db.sqlite3`. Detén un servidor anterior con **Ctrl+C** antes de arrancarlo.

El script configura los hosts y orígenes de desarrollo exactos para Codespaces
y `https://localhost:8000` / `https://127.0.0.1:8000`, manteniendo CSRF activo.
Respeta los valores de entorno que ya hayas definido. Si conservas una configuración
antigua incorrecta, ejecuta antes:

```bash
unset DJANGO_ALLOWED_HOSTS DJANGO_CSRF_TRUSTED_ORIGINS
bash scripts/dev.sh
```

Después de cambiar orígenes, recarga la página de acceso antes de enviar el formulario.

## Usuarios y permisos

Con el superusuario, entra en `/admin/` y asigna grupos a cada usuario:

| Grupo | Permisos en el inventario |
| --- | --- |
| Consulta inventario | Consultar obras, catálogo de ubicaciones y movimientos |
| Gestión inventario | Consultar, añadir y editar obras y ubicaciones; consultar y registrar movimientos |

`python manage.py crear_roles` es idempotente: prepara los grupos y no asigna
usuarios. No concede permiso de borrado. Para usar el inventario no hace falta
marcar «Es parte del personal» (staff); este estado solo habilita la entrada a
administración, donde además se comprueban los permisos de cada modelo.
Un usuario sin permisos de inventario solo puede acceder al inicio.

## Configuración

- `DJANGO_DEBUG`: `1` para desarrollo (predeterminado), `0` para producción.
- `DJANGO_SECRET_KEY`: obligatoria con DEBUG desactivado; introducir mediante el
  gestor de secretos del alojamiento, nunca en Git.
- `DJANGO_ALLOWED_HOSTS`: hosts permitidos separados por comas.
- `DJANGO_CSRF_TRUSTED_ORIGINS`: orígenes HTTPS autorizados separados por comas.
- SQLite local: `db.sqlite3`, excluida de Git.

Esta configuración es de desarrollo. Producción requiere servidor WSGI/ASGI,
HTTPS, gestión de estáticos, copias de seguridad y configuración de base de datos.
Con DEBUG desactivado se exige clave secreta, se fuerza HTTPS y se activan cookies
seguras. No se ha desplegado un servicio público.

## Comprobaciones

```bash
python manage.py check
python manage.py test
python manage.py makemigrations --check --dry-run
python manage.py collectstatic --noinput
ruff check config gebichart manage.py
```

GitHub Actions ejecuta esas comprobaciones en cada push y PR. Las pruebas cubren
acceso, permisos de consulta/alta/edición, validación, códigos duplicados,
búsqueda y filtros, paginación, escape de contenido, CSRF y recursos originales.

## Identidad visual

Los recursos se sirven directamente desde
`GEBICHART_INTEGRACION_CODEX/marca_original/static/`, conservando sus bytes.
El CSS propio está en `gebichart/static/gebichart/css/app.css`. Se utilizan Georgia,
Segoe UI y Arial, sin fuentes propietarias. El manual de imagen corporativa se conserva intacto.

Las capturas de `docs/screenshots/inventario-*`, `ficha-*` y `formulario-*`
contienen únicamente datos ficticios de revisión, que no se cargan en la base
de datos de la aplicación. Las capturas `home-*` y `login-desktop.jpg` documentan
la primera versión.

## Galería de imágenes

En **Añadir obra** y **Editar ficha** puedes seleccionar varias fotografías.
También puedes abrir una ficha y usar **Galería de imágenes → Seleccionar imágenes
→ Subir imágenes**. La descripción opcional se aplica al conjunto seleccionado.
Al editar sin seleccionar nuevos archivos se conservan todas las imágenes existentes.
Para eliminar una imagen, utiliza su enlace **Eliminar imagen** y confirma la acción.
Selecciona la miniatura para abrir el original en otra pestaña.

- Formatos admitidos: JPG, PNG y WebP, comprobados por contenido con Pillow.
- Límites: 10 MB y 40 megapíxeles por imagen; 10 archivos y 50 MB por envío.
- Consulta: permiso `view_obra`. Subida/eliminación en una obra existente:
  `view_obra` + `change_obra`. Durante el alta, basta con `view_obra` + `add_obra`.
  Los grupos existentes ya incluyen los permisos correspondientes.
- Las imágenes se guardan en `media/`, fuera de Git, con nombres aleatorios.
  Se conservan los bytes originales y no se alteran las fotografías.
- Los archivos se sirven mediante rutas protegidas de la aplicación, también
  para lectores. No existe una ruta pública `/media/`.
- Las eliminaciones borran el archivo después de confirmar la transacción;
  una subida fallida revierte los registros y limpia los archivos escritos.
- En administración Django, guarda la obra y utiliza **Ver y gestionar fotografías**
  para abrir la galería de la ficha.

Al actualizar, `bash scripts/dev.sh` instala Pillow y aplica la nueva migración.
Recarga la ficha después de reiniciar el servidor. Las copias de seguridad deben
incluir `db.sqlite3` **y** `media/`. El almacenamiento de un Codespace es de desarrollo;
para producción se necesita almacenamiento persistente y acceso privado equivalente.

Las capturas `docs/screenshots/galeria-1440.jpg` y `galeria-375.jpg` muestran
la galería con imágenes sintéticas de prueba, sin obras ni datos reales.

## Edificios, plantas y ubicaciones

1. Entra en **Ubicaciones → Añadir edificio** y registra su código, nombre y,
   opcionalmente, dirección y descripción.
2. En el edificio pulsa **Añadir planta**. El orden permite situar sótanos
   antes de la planta baja y las plantas superiores.
3. En una planta pulsa **Añadir ubicación** para registrar una sala, depósito
   u otro espacio. Puedes abrir su ficha para consultar las obras asignadas.
4. En **Editar ficha** de una obra, selecciona **Ubicación del catálogo**.
   También puedes utilizar **Añadir obra aquí** desde la ficha de un espacio.

La ubicación en texto libre se mantiene exactamente como estaba. No se intentan
interpretar ni convertir automáticamente las ubicaciones anteriores. Si seleccionas
un espacio del catálogo, su ruta completa pasa a ser la ubicación actual y el
texto previo sigue apareciendo como referencia. Quitar la selección del catálogo
vuelve a mostrar el texto libre. Las fotografías y los otros datos se conservan.

El inventario permite buscar por edificio, planta o espacio y filtrar por edificio.
El catálogo se puede buscar por código/nombre del edificio, dirección, planta o espacio.
Las listas de edificios y de obras de un espacio tienen paginación.

Los códigos de edificio son únicos; los nombres de plantas no pueden repetirse
dentro del mismo edificio, ni los nombres de espacios dentro de una planta.
Al editar se pueden corregir etiquetas y descripciones, pero no cambiar el edificio
de una planta existente ni la planta de un espacio existente. Para ubicar una obra
en otro lugar, utiliza **Registrar movimiento** desde su ficha para documentar el cambio.
La edición de la ficha sigue permitiendo corregir ubicaciones; esas correcciones no
crean movimientos automáticamente.

La base de datos protege de borrado los edificios con plantas, las plantas con
espacios y los espacios con obras asignadas. Los grupos de consulta/gestión se
actualizan con `python manage.py crear_roles`, ejecutado automáticamente por
`bash scripts/dev.sh`; se conservan las pertenencias de los usuarios y no se conceden
permisos de borrado. La gestión del catálogo también está disponible en administración.

Las capturas `ubicaciones-1440.jpg`, `ubicaciones-375.jpg`, `espacio-1440.jpg` y
`espacio-375.jpg` de `docs/screenshots/` muestran datos ficticios de revisión.

## Imprimir listados

- **Inventario → Imprimir listado**: respeta búsqueda, tipo, conservación y edificio.
- **Ubicaciones → Imprimir listado**: imprime edificios, plantas y espacios del
  catálogo, con su búsqueda y selección de edificio. Incluye edificios sin plantas
  y plantas sin espacios.
- **Ficha de una ubicación → Imprimir obras de esta ubicación**: todas sus obras.
- **Usuarios → Imprimir listado**: listado de cuentas con nombre, correo, grupos y
  estado, con búsqueda y filtros por estado y grupo. También se accede desde
  **Administración → Usuarios → Listado e impresión de usuarios**.

La vista previa incluye todos los resultados, aunque el listado de pantalla tenga
varias páginas. Pulsa **Imprimir / Guardar PDF** y elige la impresora o **Guardar
como PDF** en el diálogo del navegador. El documento está preparado para A4
horizontal, con cabeceras de tabla repetidas, fecha/hora de Madrid y resumen de
filtros. Los botones y la navegación se ocultan en la impresión.

Las rutas de impresión requieren los mismos permisos de consulta que sus listas.
Para consultar/imprimir usuarios hace falta **Can view user / Ver usuario**
(`auth.view_user`), además de iniciar sesión. Ser staff o pertenecer a un grupo de
inventario no lo concede. El superusuario tiene acceso; no se cambian los grupos
ni los permisos existentes. No se incluyen contraseñas, hashes ni tokens en los
campos del listado. Las respuestas se sirven con caché privada/no-store.

La impresión es de solo lectura y no necesita enviar formularios POST. No modifica
obras, imágenes, ubicaciones ni cuentas. No añade migraciones ni dependencias.
Actualiza con `git pull --ff-only` y reinicia mediante `bash scripts/dev.sh`.

Las capturas `impresion-*` de `docs/screenshots/` utilizan únicamente registros
ficticios de revisión. Los PDF utilizados en las pruebas no se incorporan al repositorio.


## Movimientos de obras

1. Abre una obra en el inventario y pulsa **Registrar movimiento** en su historial.
2. Selecciona **Traslado**, **Cesión**, **Devolución**, **Restauración** o
   **Almacenamiento**, e indica la fecha en que ocurrió.
3. El origen se toma automáticamente de la ubicación actual. Si todavía no hay
   ubicación, queda identificado como «Sin ubicación documentada».
4. Elige un destino del catálogo **o** escribe uno externo, por ejemplo un taller
   de restauración, museo o almacén. No se admiten ambos a la vez ni el mismo origen.
5. Añade comentarios opcionales sobre el motivo: «Por orden de Alcaldía»,
   «Atendiendo la solicitud de…», «Por traslado a exposición» o
   «Por remodelación/reforma de la ubicación original».
6. Guarda: el movimiento y la nueva ubicación se registran en una única transacción.

La ficha muestra los diez últimos movimientos y enlaza al historial completo.
**Movimientos** en el menú permite buscar por obra, origen, destino y comentarios,
filtrar por tipo y consultar los resultados paginados. Cada movimiento conserva
una copia del nombre completo de origen y destino, aunque después se renombren
los espacios del catálogo. Internamente se guarda también quién lo registró y cuándo.

Se registran movimientos ya realizados, sin fechas futuras y en orden cronológico
por obra. Los movimientos del mismo día deben introducirse en su orden real;
el último registrado será el primero del historial. No se gestionan reservas,
cesiones pendientes ni devoluciones automáticas: una devolución es otro movimiento.
Si la obra cambia mientras el formulario está abierto, es necesario recargarlo;
un segundo envío del mismo formulario no duplica el registro.

Los movimientos pueden editarse desde su registro, conservando quién cambió los datos,
cuándo y los valores anteriores y posteriores. No se ofrece borrado del historial.
La administración mantiene una consulta de solo lectura y enlaza al registro para editarlo.
Los registros impiden borrar obras o espacios que forman parte de su historial.
El borrado de una cuenta no borra los movimientos que registró.

Para consultar hacen falta `view_obra` y `view_movimiento`. Para registrar,
además `change_obra` y `add_movimiento`. `crear_roles` añade la consulta al grupo
**Consulta inventario** y el registro al grupo **Gestión inventario**, conservando
las pertenencias y sin conceder borrado. El grupo de gestión recibe también
`change_movimiento` para editar, adjuntar documentos y completar revisiones. Los grupos
personalizados deben recibir los nuevos permisos de forma explícita.

### Actualizar el Codespace conservando datos

Guarda una copia de `db.sqlite3` y `media/` y detén el servidor con Ctrl+C.
Después de integrar la PR, con el repositorio en `main` y sin cambios pendientes:

```bash
git pull --ff-only
bash scripts/dev.sh
```

El script aplica la migración `0004_movimiento` y actualiza los permisos. La migración
crea la tabla del historial; no modifica ni elimina obras, fotos, ubicaciones,
usuarios ni grupos existentes. No inventa movimientos para los datos anteriores.


### Edición, documentos y revisiones

Abre **Movimientos → Ver movimiento → Editar y adjuntar documentos**. Se pueden
corregir tipo, fecha, origen, destino y comentarios, añadir una fecha de revisión
opcional y adjuntar documentos. También pueden adjuntarse documentos al registrar
el movimiento. La obra a la que pertenece y la autoría/fecha de registro se conservan.

La fecha de movimiento debe respetar el orden del historial y no ser futura. Corregir
un registro histórico no cambia los posteriores ni desplaza la obra de su ubicación
actual. Si se corrige el destino del último movimiento, la ubicación actual se
actualiza junto con la corrección, siempre que todavía corresponda a ese movimiento.
Si la ubicación actual se corrigió por otra vía, se requiere registrar un movimiento
nuevo para cambiar el destino. Un cambio de etiqueta en el catálogo no reescribe los
nombres históricos al guardar comentarios. Un formulario obsoleto no sobrescribe
una edición más reciente. El detalle muestra las 20 modificaciones más recientes
con sus diferencias; todas se conservan en la base de datos.

**Documentos:** PDF, correos exportados como EML o MSG y fotos JPG/JPEG, PNG o WebP.
Para adjuntar un correo, guárdalo desde tu cliente de correo y selecciona su archivo;
no se necesita conectar ninguna cuenta de correo. Hasta 10 archivos por envío,
20 MB por archivo y 50 MB en conjunto; las fotos tienen un máximo de 40 megapíxeles.
Se comprueban extensión y contenido básico (las imágenes se verifican con Pillow).
No se ejecutan ni previsualizan documentos. Cada adjunto se descarga por una ruta
privada con comprobación de permisos; se conserva el nombre original para la descarga
y se utiliza un nombre aleatorio en almacenamiento. Los archivos existentes se
conservan al editar. No se ofrece borrado de adjuntos en esta versión.
Un fallo al guardar los adjuntos revierte la operación y limpia los archivos escritos.

**Fecha de revisión:** sirve para el vencimiento de un préstamo, una fecha prevista
de restauración u otro seguimiento. Es independiente de la fecha del movimiento,
puede ser futura y no puede preceder al movimiento. No altera la ubicación ni crea
una devolución automáticamente. Los movimientos antiguos empiezan sin fecha de revisión.

En **Inicio → Avisos de revisión de movimientos** aparecen las revisiones pendientes
cuya fecha es anterior al día actual de Madrid, ordenadas por la más antigua. La fecha
de hoy todavía no se considera vencida. Se muestran diez avisos y un enlace al listado
completo filtrado. Los avisos se calculan cada vez que se abre la página, sin tareas
programadas ni envíos de correo. No se ocultan por el mero hecho de registrar un
movimiento posterior: cada revisión pendiente debe resolverse expresamente.

En el detalle, **Marcar revisión como realizada** guarda quién la realizó y cuándo y
retira el aviso de Inicio. En edición se puede desmarcar **Revisión realizada** para
reabrirla. Cambiar la fecha de revisión también la vuelve a dejar pendiente; borrar
la fecha elimina el seguimiento si se desmarca la revisión realizada. La documentación
adjunta y el historial de cambios se conservan.

La consulta de registros, adjuntos y avisos exige `view_obra` + `view_movimiento`.
La edición, subida de adjuntos a registros existentes y revisión exigen además
`change_obra` + `change_movimiento`. Los lectores pueden consultar avisos y descargar
los adjuntos, pero no modificarlos ni completar revisiones. El script de arranque
aplica también la migración `0005` y actualiza los permisos del grupo de gestión sin
cambiar sus miembros. La migración añade campos y tablas conservando todos los datos.
Las copias de seguridad deben seguir incluyendo **db.sqlite3 y media/**; esta última
contiene ahora también los documentos de movimientos.
