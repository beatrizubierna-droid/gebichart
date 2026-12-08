# GEBICHART · Manual de usuario

**Gestión de bienes culturales histórico-artísticos**  
Edición: 8 de diciembre de 2026.  
Dirigido a personas que consultan o gestionan el inventario y a quienes administran sus cuentas.

Este manual describe las funciones integradas en la aplicación: inventario, fotografías, catálogo de ubicaciones, movimientos, documentos, revisiones e impresión. Los ejemplos de obras, edificios, personas y fechas son ficticios. La disponibilidad de cada botón depende de los permisos de la cuenta.

## Índice

1. Primeros pasos y perfiles de acceso
2. Pantalla de inicio y navegación
3. Consultar y mantener el inventario
4. Galería de fotografías de una obra
5. Edificios, plantas y ubicaciones
6. Registrar movimientos
7. Consultar y editar movimientos
8. Adjuntar y descargar documentos
9. Fechas de revisión y avisos vencidos
10. Imprimir y guardar en PDF
11. Usuarios, grupos y administración
12. Ejemplo completo: préstamo, revisión y devolución
13. Resolver incidencias frecuentes
14. Conservación de datos y uso en Codespaces
15. Referencia rápida y glosario

## 1. Primeros pasos y perfiles de acceso

### 1.1. Entrar y salir

1. Abre la dirección de la aplicación que te facilite la persona administradora.
2. Si el puerto de Codespaces es privado, identifica primero tu cuenta en GitHub con acceso al Codespace. Este acceso es independiente de las credenciales de GEBICHART.
3. En la pantalla de acceso de GEBICHART, introduce tu usuario y contraseña.
4. Después de entrar se abre **Inicio**. Comprueba el nombre de usuario de la cabecera.
5. Al terminar, pulsa **Cerrar sesión**, especialmente en equipos compartidos.

Cada persona debe utilizar su propia cuenta. No incluyas contraseñas en comentarios, documentos del inventario ni capturas de pantalla. Si olvidas tu contraseña, solicita su cambio a la persona administradora; no hay un proceso de recuperación por correo en la aplicación.

### 1.2. Qué permite cada perfil

| Función | Consulta inventario | Gestión inventario |
| --- | --- | --- |
| Consultar obras, fotografías y ubicaciones | Sí | Sí |
| Consultar movimientos y descargar sus documentos | Sí | Sí |
| Ver avisos de revisiones vencidas | Sí | Sí |
| Imprimir fichas y listados de patrimonio | Sí | Sí |
| Añadir y editar obras y ubicaciones | No | Sí |
| Añadir y eliminar fotografías de obras | No | Sí |
| Registrar y editar movimientos; adjuntar documentos | No | Sí |
| Marcar revisiones realizadas o reabrirlas | No | Sí |
| Consultar el listado de usuarios | Requiere permiso específico | Requiere permiso específico |
| Administrar cuentas y grupos | Requiere acceso administrativo | Requiere acceso administrativo |

La tabla corresponde a los grupos estándar. Una cuenta puede tener permisos personalizados. Pertenecer a **Gestión inventario** no convierte a la persona en administradora de usuarios. Si falta una opción, solicita que revisen tus permisos.

## 2. Pantalla de inicio y navegación

El menú principal ofrece **Inicio**, **Inventario**, **Ubicaciones**, **Movimientos** y, cuando corresponda, **Usuarios** y **Administración**.

En **Inicio** puedes consultar el número de obras y acceder a las funciones disponibles. El apartado **Avisos de revisión de movimientos** muestra las revisiones pendientes cuya fecha ya ha pasado. Incluye hasta diez avisos, empezando por la fecha más antigua, y un enlace al listado completo. Si no existen avisos, se indica expresamente.

Selecciona **Revisar movimiento** para abrir el registro asociado a un aviso. Consultarlo no lo da por revisado: hay que registrar expresamente que la revisión se ha realizado.

En pantallas pequeñas, las tablas amplias pueden desplazarse horizontalmente. Las listas extensas tienen controles **Anterior** y **Siguiente**. Cambiar de página no elimina registros.

## 3. Consultar y mantener el inventario

### 3.1. Buscar una obra

1. Entra en **Inventario**.
2. Escribe un código, título, autoría o una referencia a la ubicación.
3. Si lo necesitas, selecciona filtros de **Tipo de bien**, **Conservación** o **Edificio**.
4. Pulsa **Buscar**. Puedes combinar búsqueda y filtros.
5. Abre el título para consultar la ficha o pulsa **Limpiar filtros** para recuperar el listado completo.

La búsqueda de ubicación incluye referencias del catálogo, como edificio, planta y sala, además del texto libre de la ficha. El filtro por edificio utiliza la ubicación vinculada al catálogo; un edificio escrito únicamente en texto libre no equivale a una vinculación.

### 3.2. Registrar una obra

1. Pulsa **Añadir obra** desde Inventario o Inicio.
2. Completa los campos obligatorios y los datos que conozcas.
3. Selecciona la ubicación del catálogo si ya existe, o escribe una referencia libre.
4. Opcionalmente, selecciona fotografías.
5. Pulsa **Guardar obra**. Si aparece un error, revisa los campos indicados.

| Campo | Qué debes indicar |
| --- | --- |
| Código de inventario | Identificador único, sin espacios. Se guarda en mayúsculas. Admite letras A–Z, números, punto, guion, barra y guion bajo. |
| Título | Nombre de la obra. Es obligatorio. |
| Tipo de bien | Pintura, escultura, dibujo, grabado, fotografía, artes decorativas u otro. Es obligatorio. |
| Autoría | Autor o referencia de atribución, si se conoce. |
| Técnica y materiales | Procedimientos y materiales empleados. |
| Datación | Fecha, periodo o referencia como «siglo XIX» o «ca. 1920». |
| Dimensiones | Medidas con unidades y orden de lectura. |
| Estado de conservación | Sin evaluar, bueno, regular o malo. Inicialmente figura «Sin evaluar». |
| Ubicación del catálogo | Edificio, planta y espacio seleccionados entre los registrados. |
| Ubicación en texto libre | Referencia descriptiva o ubicación externa. |
| Descripción y observaciones | Información complementaria de la obra. |

No se admite un código de inventario ya utilizado. Para registrar una nueva obra utiliza otro código; para corregir una existente abre su ficha y pulsa **Editar ficha**.

### 3.3. Editar y consultar la ubicación actual

En la ficha pulsa **Editar ficha**, realiza las correcciones y guarda. Editar sin seleccionar nuevas fotografías conserva las existentes.

Si hay una ubicación del catálogo seleccionada, esta se muestra como ubicación actual. El texto libre anterior se conserva como referencia. Si se quita la selección del catálogo, vuelve a utilizarse el texto libre.

**Para documentar un desplazamiento físico de una obra utiliza Registrar movimiento.** Cambiar la ubicación desde Editar ficha es una corrección de datos y no crea automáticamente un movimiento en el historial.

## 4. Galería de fotografías de una obra

### 4.1. Añadir fotografías

Puedes seleccionar fotografías al crear o editar una obra. Para añadirlas después:

1. Abre la ficha y ve a **Galería de imágenes**.
2. En **Añadir imágenes**, selecciona uno o varios archivos.
3. Añade una descripción opcional. Se aplicará a todas las imágenes de ese envío.
4. Pulsa **Subir imágenes** y comprueba las miniaturas.

Formatos admitidos: **JPG, PNG y WebP**. Límites: **10 MB por imagen**, **40 megapíxeles**, **10 imágenes por envío** y **50 MB en conjunto**. No basta con cambiar la extensión de un archivo para convertirlo a un formato admitido.

Selecciona una miniatura para abrir el original en otra pestaña. Para eliminar una fotografía, pulsa **Eliminar imagen** y confirma en la pantalla siguiente. Si necesitas conservarla, descárgala antes de eliminarla: no existe papelera en la galería.

Si una subida falla, revisa el mensaje y vuelve a seleccionar los archivos antes de reenviar el formulario. Los navegadores no recuperan automáticamente la selección de archivos.

### 4.2. Fotografía de obra o documento de movimiento

Usa la **galería de la obra** para las fotografías generales del bien. Usa los **documentos del movimiento** para pruebas de entrega, estado de conservación durante un traslado, justificantes o fotografías relacionadas con ese movimiento. Adjuntar una foto al movimiento no la añade a la galería general, ni sucede lo contrario.

## 5. Edificios, plantas y ubicaciones

El catálogo se organiza en tres niveles: **Edificio → Planta → Ubicación**. Una ubicación puede ser una sala, despacho, depósito u otro espacio concreto.

### 5.1. Crear la estructura

1. En **Ubicaciones**, pulsa **Añadir edificio**. Indica código y nombre; puedes completar dirección y descripción.
2. Dentro del edificio, pulsa **Añadir planta**. Indica su nombre y orden, por ejemplo −1 para sótano, 0 para baja y 1 para primera.
3. En la planta, pulsa **Añadir ubicación** y registra el nombre del espacio y su descripción opcional.
4. Abre una ubicación para ver las obras asignadas.

Los códigos de edificio son únicos. No puede repetirse el nombre de una planta dentro del mismo edificio ni el nombre de una ubicación dentro de la misma planta. Esos nombres sí pueden existir en edificios o plantas diferentes.

### 5.2. Consultar, corregir y asignar obras

Utiliza **Buscar en el catálogo** para localizar edificios, plantas o espacios. Desde cada elemento puedes editar sus etiquetas y descripciones si tienes permiso.

La pertenencia de una planta a su edificio y de una ubicación a su planta se conserva al editar. Si necesitas otro espacio en una estructura distinta, créalo en el lugar adecuado y documenta el traslado de la obra mediante un movimiento.

Desde la ficha de una ubicación, **Añadir obra aquí** inicia el alta con ese espacio seleccionado. Para vincular una obra existente que aún no tenía una ubicación bien documentada, puedes corregir su ficha. Para un cambio físico, registra un movimiento.

Renombrar un espacio actualiza cómo se presenta en el catálogo y en las obras vinculadas; los textos de origen y destino ya guardados en movimientos conservan su denominación histórica. La aplicación protege los elementos que tienen registros relacionados frente a su borrado.

## 6. Registrar movimientos

### 6.1. Tipos disponibles

| Tipo | Ejemplo de uso |
| --- | --- |
| Traslado | Cambio de sala, edificio o destino por exposición o reforma. |
| Cesión | Salida a una entidad receptora o préstamo. |
| Devolución | Retorno de una obra tras una cesión u otra salida. |
| Restauración | Envío o traslado a un taller o espacio de intervención. |
| Almacenamiento | Entrada en un depósito o almacén. |

Los tipos clasifican el registro. Una cesión no genera por sí sola una devolución ni un contrato. Cada devolución o desplazamiento posterior debe registrarse como otro movimiento.

### 6.2. Registrar un desplazamiento paso a paso

1. Abre la obra en Inventario.
2. En **Historial de movimientos**, pulsa **Registrar movimiento**.
3. Comprueba la **Ubicación de origen**, tomada de la ficha actual. Si no se conoce, se registrará «Sin ubicación documentada».
4. Selecciona el tipo y la **Fecha del movimiento**.
5. Indica el destino: elige una **Ubicación de destino del catálogo** o completa la **Ubicación de destino en texto libre**. Debes utilizar una de las dos opciones, no ambas.
6. Escribe los **Comentarios / razón del movimiento**, si corresponde.
7. Opcionalmente, indica una **Fecha de revisión** y selecciona documentos relacionados.
8. Pulsa **Registrar movimiento y actualizar ubicación**.
9. Comprueba que la ficha muestra el nuevo destino como ubicación actual y el movimiento en el historial.

Un destino externo puede expresarse como «Taller de restauración de ejemplo, dirección…» o «Museo de ejemplo, sala temporal». Utiliza información suficiente para identificarlo.

Ejemplos de comentarios: «Por orden de Alcaldía»; «Atendiendo la solicitud de la entidad receptora»; «Por traslado a exposición»; «Por remodelación/reforma de la ubicación original». El comentario permite ampliar el motivo, pero no sustituye al tipo ni al destino.

### 6.3. Reglas de registro

La fecha de movimiento corresponde a un hecho ya realizado: no se admiten fechas futuras ni anteriores al último movimiento de esa obra. Si hubo varios en un día, introdúcelos en el orden en que sucedieron. El último registrado será el primero del historial para esa fecha.

El destino debe ser distinto del origen. Si la obra ha cambiado mientras tenías abierto el formulario, recarga y comprueba el origen antes de continuar. Un segundo envío del mismo formulario no debe utilizarse para registrar otro movimiento.

Para un traslado al catálogo, el texto libre previo de la obra queda como referencia. Para un destino externo, este pasa a ser su ubicación actual en texto libre.

## 7. Consultar y editar movimientos

### 7.1. Consultar el historial

La ficha de una obra muestra los **diez movimientos más recientes**. Pulsa **Consultar todo el historial de esta obra** para ver el resto.

En **Movimientos**, busca por código o título de obra, origen, destino o comentarios, y filtra por tipo. Los resultados están paginados. El historial de una obra mantiene ese filtro al buscar; **Limpiar filtros** vuelve al listado general.

Pulsa **Ver movimiento** para consultar todos sus datos, documentos, estado de revisión y cambios. Cada registro conserva quién lo creó y cuándo. Las ubicaciones de origen y destino se guardan como referencia histórica, incluso si después se renombra el catálogo.

### 7.2. Editar un registro

1. Abre **Ver movimiento**.
2. Pulsa **Editar y adjuntar documentos**, o utiliza **Editar** en el listado.
3. Corrige tipo, fecha, origen, destino o comentarios. También puedes gestionar la revisión y añadir documentos.
4. Pulsa **Guardar cambios y adjuntos**.
5. Revisa los datos guardados y el **Historial de cambios**.

La obra a la que pertenece el movimiento, su creador y su fecha original de registro se conservan. La edición guarda quién realizó el cambio, cuándo y los valores anteriores y posteriores. El detalle muestra hasta las veinte modificaciones más recientes; las anteriores siguen conservadas en la base de datos.

### 7.3. Efecto de las correcciones

Corregir un movimiento histórico no modifica automáticamente los posteriores ni la ubicación actual. Comprueba la coherencia de las referencias cuando corrijas un dato antiguo.

Si corriges el destino del **último movimiento**, también se actualiza la ubicación actual de la obra, siempre que siga correspondiendo a ese registro. Si la ubicación ya se corrigió por otra vía, la aplicación impide que esa edición la sobrescriba y solicita un movimiento nuevo para cambiar el destino.

La fecha editada debe respetar el orden del historial y no ser futura. Si otra persona ha editado el registro mientras tu formulario estaba abierto, recarga antes de guardar. La aplicación no ofrece borrado de movimientos.

## 8. Adjuntar y descargar documentos

### 8.1. Añadir documentos a un movimiento

1. Al registrar el movimiento, o desde **Editar y adjuntar documentos**, localiza **Adjuntar documentos**.
2. Selecciona los archivos que estén directamente relacionados con ese movimiento.
3. Guarda el formulario.
4. En **Ver movimiento → Documentos relacionados**, comprueba que aparecen.

| Tipo | Formatos admitidos |
| --- | --- |
| Documentos | PDF |
| Correos guardados como archivo | EML o MSG |
| Fotografías | JPG/JPEG, PNG o WebP |

Puedes adjuntar hasta **10 archivos por envío**, con un máximo de **20 MB por archivo** y **50 MB en conjunto**. Las fotografías tienen un límite de **40 megapíxeles**. El límite de 20 MB corresponde a los adjuntos del movimiento; la galería general de la obra mantiene su límite de 10 MB por imagen.

Para adjuntar un correo, guárdalo o expórtalo desde tu programa de correo en EML o MSG. Después selecciona ese archivo. GEBICHART no se conecta a tu buzón. Si no puedes exportarlo a uno de esos formatos, puedes guardar su contenido como PDF desde el programa de correo.

### 8.2. Descargar y conservar

Pulsa **Descargar [nombre del archivo]** en el movimiento. Los documentos se descargan; no se ofrece una vista previa integrada. El acceso requiere iniciar sesión y tener permiso de consulta de movimientos.

Los documentos existentes se conservan al editar. En esta versión no hay una opción de borrado de adjuntos. Si un documento necesita rectificación, añade la versión correcta y explica la sustitución en los comentarios.

Si un archivo no se admite, comprueba su formato real, tamaño y contenido. Cambiar únicamente su extensión no lo convierte. Si el guardado falla, comprueba el mensaje, vuelve a seleccionar los archivos y reintenta después de resolver el problema.

## 9. Fechas de revisión y avisos vencidos

### 9.1. Programar el seguimiento

La **Fecha de revisión** es opcional e independiente de la fecha del movimiento. Puede ser futura, pero no anterior al movimiento. Utilízala, por ejemplo, para:

- Vencimiento de un préstamo o cesión.
- Fecha prevista de restauración o control de su avance.
- Revisión de una obra almacenada o de una ubicación temporal.

La fecha no cambia la ubicación, no ejecuta una devolución ni crea una tarea en un calendario externo. Los movimientos antiguos que no tenían este dato quedan sin fecha hasta que se editen.

### 9.2. Cómo se muestran los avisos

En **Inicio → Avisos de revisión de movimientos** aparecen los registros cuya revisión sigue pendiente y cuya fecha es **anterior al día actual**, según la fecha de Madrid. Una revisión fechada para hoy todavía no se considera vencida.

Por ejemplo, una revisión del 7 de diciembre aparece vencida el día 8 si no se ha completado. Los avisos se calculan al abrir o recargar la página. No se envían correos automáticos ni notificaciones fuera de la aplicación.

Selecciona **Consultar todas las revisiones vencidas** para abrir el listado completo filtrado. Registrar un movimiento posterior no elimina el aviso de uno anterior: cada revisión debe resolverse expresamente.

### 9.3. Completar, reprogramar o reabrir una revisión

1. Abre el movimiento desde el aviso o el listado.
2. Comprueba sus datos y documentos. Si procede, completa los comentarios mediante edición.
3. Pulsa **Marcar revisión como realizada**.
4. La aplicación guarda quién la realizó y cuándo, y retira el aviso de pendientes vencidos.

Para reprogramarla, edita la **Fecha de revisión**. Cambiarla vuelve a dejar la revisión pendiente, aunque antes estuviera realizada. Para reabrir una revisión sin cambiar la fecha, desmarca **Revisión realizada** en edición.

Para retirar una fecha de seguimiento, borra la fecha y deja desmarcada **Revisión realizada** antes de guardar. Completar o reabrir revisiones no modifica los documentos ni la ubicación de la obra. Si ha habido una devolución real, regístrala además como un nuevo movimiento.

## 10. Imprimir y guardar en PDF

### 10.1. Ficha individual de una obra

1. Abre la obra y pulsa **Imprimir / Guardar PDF**.
2. Comprueba la vista de impresión: incluye los datos guardados de la ficha y su galería de fotografías.
3. Pulsa **Imprimir / Guardar PDF** en la vista previa.
4. En el diálogo del navegador, elige una impresora o **Guardar como PDF**.

La ficha está preparada para **A4 vertical**. Si abres la impresión desde Editar ficha, se utilizan los datos ya guardados; guarda antes las modificaciones que quieras incluir. La ficha imprimible no incorpora el historial de movimientos ni sus documentos adjuntos.

### 10.2. Listados disponibles

| Pantalla de origen | Acción |
| --- | --- |
| Inventario | Imprimir listado, respetando la búsqueda y los filtros activos. |
| Ubicaciones | Imprimir listado de edificios, plantas y espacios. |
| Ficha de una ubicación | Imprimir obras de esta ubicación. |
| Usuarios, si tienes permiso | Imprimir listado, con sus filtros activos. |

Los listados están preparados para **A4 horizontal** e incluyen todos los resultados de la consulta, no solo la página visible. Las cabeceras, totales y filtros ayudan a identificar lo impreso. En el diálogo del navegador puedes revisar orientación, escala, márgenes y encabezados/pies añadidos por el propio navegador.

La impresión no modifica los registros. En esta versión no hay un botón específico de impresión de movimientos ni una exportación conjunta de sus adjuntos; estos se descargan desde cada movimiento.

## 11. Usuarios, grupos y administración

### 11.1. Consultar el listado de usuarios

La opción **Usuarios** solo aparece con permiso específico de consulta de cuentas. Permite buscar por usuario, nombre, correo o grupo, y filtrar por estado activo/inactivo y por grupo. Desde allí también puedes imprimir el listado.

El listado no muestra contraseñas. Los grupos de consulta o gestión del inventario no conceden por sí solos acceso a esta pantalla.

### 11.2. Tareas de la persona administradora

Desde **Administración → Usuarios**, una persona con los permisos adecuados puede crear o revisar cuentas, establecer contraseñas, activar o desactivar usuarios y asignar grupos.

Para dar acceso ordinario, asigna **Consulta inventario** o **Gestión inventario**, según las tareas. No marques **Superusuario** ni **Es parte del personal** por el mero hecho de permitir gestionar obras: el acceso administrativo es una responsabilidad distinta.

Si varias personas deben trabajar, utiliza cuentas individuales. Facilita a cada una su contraseña por un canal privado. Dar credenciales solo a dos personas no desactiva otras cuentas existentes: la persona administradora debe revisar qué cuentas siguen activas y qué permisos tienen, conservando el acceso administrativo necesario.

Si alguien solo ve Inicio, o no ve un botón de edición, comprueba sus grupos y permisos. Después de una modificación de permisos puede cerrar sesión y volver a entrar. No hay autorregistro público de usuarios en GEBICHART.

## 12. Ejemplo completo: préstamo, revisión y devolución

Ejemplo ficticio: obra **EJ-001**, «Paisaje de ejemplo», ubicada inicialmente en **Edificio de ejemplo / Baja / Sala A**.

1. El 10 de noviembre de 2026 se entrega la obra a una exposición. Abre la ficha y registra una **Cesión** con esa fecha.
2. Como destino libre escribe «Museo de ejemplo / Exposición temporal». Deja sin seleccionar el destino del catálogo.
3. En comentarios escribe «Atendiendo la solicitud del museo para exposición temporal» y adjunta el PDF de la autorización y un correo EML.
4. Establece el **1 de diciembre de 2026** como fecha de revisión del préstamo y guarda. La ubicación actual pasa al museo.
5. El día 2, si nadie la ha marcado como realizada, la revisión aparece vencida en Inicio. Si vuelves el día 8 sin resolverla, continúa figurando.
6. Al gestionar el aviso, añade la información de seguimiento y marca la revisión como realizada. Esto retira el aviso, pero la obra sigue ubicada en el museo.
7. Si la obra regresa físicamente el 8 de diciembre, registra un nuevo movimiento **Devolución**, con destino del catálogo **Sala A**, y adjunta el justificante de entrega.
8. Comprueba que la ubicación actual vuelve a Sala A y que se conservan ambos movimientos y sus respectivos documentos.

Si el préstamo se prorroga, edita la fecha de revisión y documenta la razón. La nueva fecha vuelve a dejar el seguimiento pendiente. No registres una devolución mientras la obra continúe fuera.

## 13. Resolver incidencias frecuentes

| Qué ocurre | Qué debes hacer |
| --- | --- |
| No aparece una opción o un botón | Solicita revisión de grupos y permisos. Una cuenta de consulta no puede editar. |
| No encuentro una obra o movimiento | Limpia filtros, comprueba la búsqueda y revisa las páginas de resultados. |
| Código de inventario duplicado | Busca la obra existente. Corrígela o asigna otro código a una obra distinta. |
| Se exige elegir un único destino | Selecciona el catálogo o escribe texto libre; vacía la opción que no vayas a utilizar. |
| La fecha de movimiento no es válida | Comprueba que no es futura y respeta el orden del historial. |
| La revisión precede al movimiento | Elige una fecha de revisión igual o posterior a la del movimiento. |
| El formulario ha caducado o el registro ha cambiado | Guarda aparte cualquier texto pendiente, recarga, comprueba los datos actuales y vuelve a completar el formulario. Selecciona de nuevo los archivos. |
| No aparece un aviso esperado | Comprueba que existe fecha, ya ha pasado, sigue pendiente y tienes permiso de consulta. Recarga Inicio. |
| Sigue apareciendo un aviso tras una devolución | Abre la revisión anterior y márcala como realizada cuando corresponda. La devolución no la completa automáticamente. |
| No se admite un archivo | Revisa formato real, tamaño, cantidad y límites del apartado correspondiente. |
| Una foto o documento no está disponible | Comunícalo a la persona administradora: puede faltar el archivo almacenado aunque exista el registro. |
| Error 401 al abrir un enlace de Codespaces | Si el puerto es privado, comprueba el acceso de GitHub y abre el enlace actual desde Puertos. Si el error persiste, comunica la dirección y el mensaje. |
| Error 403 al entrar o enviar un formulario | Comprueba permisos. Si el mensaje menciona CSRF, recarga la pantalla de acceso y usa el enlace actual; solicita revisión técnica de la configuración si persiste. |
| La aplicación no responde | Comprueba con la persona responsable que el Codespace y el servidor de la aplicación estén encendidos. |

Al comunicar una incidencia, indica la acción que realizabas, el código de la obra y el mensaje exacto. No envíes contraseñas ni archivos privados que no sean necesarios para diagnosticarla.

## 14. Conservación de datos y uso en Codespaces

### 14.1. Dónde se conservan los datos

La instalación actual utiliza una base de datos local y una carpeta de archivos. Una copia completa debe incluir **db.sqlite3** y **media/**. La base guarda los registros; media contiene fotografías de obras y documentos de movimientos. Guardar únicamente una de las dos partes no constituye una copia completa.

Crear otro Codespace no copia automáticamente esos datos. Los cambios de código en GitHub tampoco equivalen a una copia de la base de datos y sus archivos. Antes de borrar un Codespace o migrar a otro, la persona responsable debe verificar las copias y su recuperación.

La combinación de datos entre Codespaces es una operación técnica. La aplicación no ofrece un botón general para importar ZIP ni para fusionar inventarios; no reemplaces una base con otra si necesitas conservar ambos conjuntos.

### 14.2. Abrir la aplicación

La aplicación se utiliza a través del puerto **8000**, identificado como GEBICHART en Puertos. Pueden aparecer otros puertos del entorno de VS Code; no son necesariamente otra instancia de la aplicación.

Si eres la persona responsable del Codespace, ábrelo desde GitHub, espera a que cargue el editor y, en la terminal, utiliza el procedimiento de arranque del proyecto:

```bash
cd /workspaces/gebichart
bash scripts/dev.sh
```

Mantén esa terminal abierta mientras se utiliza el servidor y abre el enlace del puerto 8000. Si ya hay un servidor activo, no arranques otro: consulta primero la terminal correspondiente. Para detenerlo utiliza Ctrl+C.

Un Codespace puede apagarse o suspenderse. Su enlace no equivale a un alojamiento permanente; las personas usuarias dependen de que el entorno y la aplicación estén en ejecución.

### 14.3. Visibilidad y cuentas

Un puerto **Private** exige acceso autorizado de GitHub además del inicio de sesión de GEBICHART. Un puerto **Public** permite que cualquiera llegue al servicio expuesto; las credenciales y permisos de GEBICHART siguen siendo necesarios para entrar a sus funciones protegidas.

La visibilidad pública no limita el acceso a dos nombres de usuario por sí sola. La gestión de cuentas activas y permisos corresponde a la persona administradora. El servidor de desarrollo de Codespaces no debe confundirse con un despliegue preparado para servicio público permanente; ese alojamiento requiere configuración y operación específicas.

## 15. Referencia rápida y glosario

### 15.1. Dónde realizar cada tarea

| Necesito… | Dónde hacerlo |
| --- | --- |
| Encontrar una obra | Inventario → Buscar. |
| Corregir su descripción | Ficha de obra → Editar ficha. |
| Añadir una foto general | Ficha de obra → Galería de imágenes. |
| Crear una sala o depósito | Ubicaciones → Edificio → Planta → Añadir ubicación. |
| Registrar una salida o traslado | Ficha de obra → Historial de movimientos → Registrar movimiento. |
| Corregir un movimiento o adjuntar un justificante | Movimientos → Ver movimiento → Editar y adjuntar documentos. |
| Descargar un documento | Ver movimiento → Documentos relacionados. |
| Ver préstamos o restauraciones pendientes de revisar | Inicio → Avisos de revisión de movimientos. |
| Dar una revisión por terminada | Ver movimiento → Marcar revisión como realizada. |
| Reprogramar una revisión | Editar movimiento → Fecha de revisión. |
| Guardar la ficha de una obra en PDF | Ficha de obra → Imprimir / Guardar PDF. |
| Consultar cuentas | Usuarios, si tienes permiso específico. |

### 15.2. Términos

**Obra:** bien cultural identificado por un código único de inventario.

**Ubicación actual:** lugar donde figura la obra en este momento; puede proceder del catálogo o de texto libre.

**Movimiento:** registro de un desplazamiento realizado, con fecha, origen, destino, tipo y comentarios.

**Documento de movimiento:** archivo vinculado a un movimiento concreto, como un justificante, correo o fotografía.

**Fecha de revisión:** fecha de seguimiento de un movimiento; puede servir como vencimiento de un préstamo, pero no ejecuta acciones automáticamente.

**Revisión vencida:** seguimiento pendiente cuya fecha es anterior al día actual de Madrid.

**Historial de cambios:** constancia de las ediciones de un movimiento, con sus valores anteriores y posteriores y la persona que los guardó.

**Grupo:** conjunto de permisos que determina qué funciones puede utilizar una cuenta.
