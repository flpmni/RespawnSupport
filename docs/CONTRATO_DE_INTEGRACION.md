# CONTRATO DE INTEGRACIÓN: RESPAWN SUPPORT

> **Estado:** VERSIÓN FINAL. Aprobado y usado por el equipo (Cristian Sanchez, Felipe Rojas e Iris/Daniela Molina) durante todo el desarrollo. Las diferencias entre lo planificado y lo implementado están en la §11.
> **Base:** borrador original del contrato + propuesta de resolución D1–D25 v5, aprobada técnicamente. Las 25 decisiones están incorporadas.
> **Fecha:** sábado 12 de diciembre
> **Propósito:** fijar los acuerdos técnicos que permiten integrar el trabajo de los tres integrantes sin interpretaciones distintas.
> **Motor de base de datos:** SQLite (definitivo).
> **Fuentes:**
>
> - `RespawnSupport_Sprints.md` y su `.docx`, citados como **[Plan]**.
> - `UML/Clases_1_dominio.mmd`, `UML/Clases_2_arquitectura.mmd`, `UML/RespawnSupport_clases.mmd` y sus PNG, citados como **[UML-Dom]** y **[UML-Arq]**.
> - `Evaluacion_Integradora_Python.pdf`, citado como **[Pauta]**.
> - Guías de GitHub, citadas como **[Guías]**.
> - `PROPUESTA_RESOLUCION_D1-D25_v5.md`, citada como **[Dn]** (por ejemplo, [D2]).

## Convenciones

| Marca | Significado |
| --- | --- |
| **[DEFINIDO]** | Acordado. Se cita la fuente o la decisión (Dn). |
| **[NO CUBIERTO]** | Punto que ni la documentación ni la v5 resuelven. Está listado en §8.2 y requiere una decisión del equipo. |

Todo lo que no lleva una marca explícita está **[DEFINIDO]**.

---

## ÍNDICE

1. [Interfaces entre clases, servicios y repositorios](#1-interfaces-entre-clases-servicios-y-repositorios)
2. [Métodos, parámetros y valores de retorno](#2-métodos-parámetros-y-valores-de-retorno)
3. [Relaciones entre entidades y esquema de base de datos](#3-relaciones-entre-entidades-y-esquema-de-base-de-datos)
4. [Responsabilidades de cada módulo](#4-responsabilidades-de-cada-módulo)
5. [Reglas de negocio compartidas](#5-reglas-de-negocio-compartidas)
6. [Excepciones](#6-excepciones)
7. [Dependencias entre módulos](#7-dependencias-entre-módulos)
8. [Decisiones técnicas D1–D25](#8-decisiones-técnicas-d1d25)
9. [Riesgos de incompatibilidad y su mitigación](#9-riesgos-de-incompatibilidad-y-su-mitigación)
10. [Inconsistencias documentales y actualizaciones pendientes](#10-inconsistencias-documentales-y-actualizaciones-pendientes)

---

## 1. INTERFACES ENTRE CLASES, SERVICIOS Y REPOSITORIOS

### 1.1. Arquitectura por capas [Plan §4 y §12, UML-Arq]

| Capa | Carpeta | Contenido |
| --- | --- | --- |
| Presentación | `presentacion/` | Menús de consola |
| Servicios | `servicios/` | Reglas de negocio, autenticación y permisos |
| Datos | `datos/` | `BaseDatos`, repositorios, scripts SQL e inicialización |
| Dominio | `dominio/` | Entidades y `FlujoEstados` |
| Utilidades | `utils/` | Excepciones y validadores |
| Pruebas | `tests/` | Pruebas por integrante |

Cada capa usa solo la capa inferior. Los repositorios no dependen de otros repositorios.

### 1.2. Acuerdos generales de código [Plan §5, D1, D6, D15, D18]

| Tema | Acuerdo |
| --- | --- |
| Constructores | Cada clase recibe lo que usa, en el orden fijado en §1.4. Solo `main.py` crea los objetos de infraestructura y los componentes que participan en la inyección de dependencias: la conexión a la BD (`BaseDatos`), los repositorios, los servicios y los menús. Esto **no** impide que los servicios o los repositorios creen instancias de las entidades del dominio (`Solicitud`, `Usuario`, `Categoria` e `Historial`) cuando las operaciones del sistema lo necesitan. |
| Atributos | Son privados (`self._nombre`) y se leen con `@property`. Solo tienen setter los atributos que un servicio necesita cambiar (D4). |
| Clases | `Permisos`, `FlujoEstados` y todos los menús son clases (D6, D18). |
| Constantes de texto | `PERFILES` en `dominio/usuario.py`, `ESTADOS` en `dominio/flujo_estados.py`, `PRIORIDADES` en `dominio/solicitud.py` y `ACCIONES` en `servicios/permisos.py` (D15). |
| Perfiles | `"Administrador"` y `"Operador"` |
| Estados | `"Pendiente"`, `"En proceso"`, `"Resuelta"` y `"Cerrada"` |
| Prioridades | `"Baja"`, `"Media"`, `"Alta"` y `"Crítica"` (con tilde) (D15) |
| Acciones de `puede()` | `"gestionar_usuarios"`, `"gestionar_categorias"`, `"gestionar_solicitudes"`, `"cancelar_solicitud"` y `"ver_reportes"` |
| Errores | `ErrorValidacion`, `ErrorPermiso` y `ErrorNoEncontrado`. Los servicios los lanzan y los menús los muestran (§6). |
| SQL | Siempre parametrizado con `?`. Nunca se arma una consulta con texto del usuario. |
| Transacciones | Las controla solo `BaseDatos` (D2, §2.1). |
| Propiedad de archivos | Cada archivo tiene un solo dueño. Si necesitas un cambio en un archivo ajeno, se lo pides a su dueño. |

### 1.3. Dependencias entre clases (flechas de asociación) [UML-Arq, D1, D7, D13, D19]

```text
MenuLogin        → ServicioAuth
MenuPrincipal    → Permisos, ServicioAuth, MenuUsuarios, MenuCategorias, MenuSolicitudes, MenuReportes
MenuUsuarios     → ServicioUsuarios
MenuCategorias   → ServicioCategorias
MenuSolicitudes  → ServicioSolicitudes, ServicioCategorias
MenuReportes     → ServicioReportes

ServicioAuth        → UsuarioRepo
ServicioUsuarios    → UsuarioRepo, ServicioAuth, Permisos
ServicioCategorias  → CategoriaRepo, Permisos
ServicioSolicitudes → SolicitudRepo, FlujoEstados, ServicioCategorias, Permisos, BaseDatos
ServicioReportes    → SolicitudRepo

UsuarioRepo, CategoriaRepo, SolicitudRepo → BaseDatos
```

Los repositorios dependen de sus entidades: `UsuarioRepo ..> Usuario`, `CategoriaRepo ..> Categoria`, `SolicitudRepo ..> Solicitud` y `SolicitudRepo ..> Historial`.

### 1.4. Constructores [D1]

Los parámetros son **posicionales** y van en este orden.

| Clase | Constructor |
| --- | --- |
| `BaseDatos` | `(ruta)` |
| `UsuarioRepo` / `CategoriaRepo` / `SolicitudRepo` | `(bd)` |
| `ServicioAuth` | `(usuario_repo)` |
| `Permisos` | `()` |
| `FlujoEstados` | `()` |
| `ServicioUsuarios` | `(usuario_repo, auth, permisos)` |
| `ServicioCategorias` | `(categoria_repo, permisos)` |
| `ServicioSolicitudes` | `(solicitud_repo, flujo_estados, servicio_categorias, permisos, bd)` |
| `ServicioReportes` | `(solicitud_repo)` |
| `MenuLogin` | `(auth)` |
| `MenuUsuarios` | `(servicio_usuarios)` |
| `MenuCategorias` | `(servicio_categorias)` |
| `MenuSolicitudes` | `(servicio_solicitudes, servicio_categorias)` |
| `MenuReportes` | `(servicio_reportes)` |
| `MenuPrincipal` | `(permisos, auth, menu_usuarios, menu_categorias, menu_solicitudes, menu_reportes)` |

**Entidades [D4]:** reciben sus atributos en el orden de UML-Dom, con `id` primero. Un objeto nuevo se crea con `id=None`.

**Orden de creación en `main.py`:** `BaseDatos`, repositorios, servicios y menús.

---

## 2. MÉTODOS, PARÁMETROS Y VALORES DE RETORNO

### 2.1. `BaseDatos` (`datos/base_datos.py`, Cristian) [D2]

| Elemento | Especificación |
| --- | --- |
| Constructor | `BaseDatos(ruta)`. Inicializa los atributos internos `_nivel = 0` y `_rollback_only = False`. |
| `conectar()` | Abre **una sola conexión** para todo el programa con `sqlite3.connect(ruta, isolation_level=None)`. Así se desactivan los `BEGIN` y `COMMIT` implícitos de Python. Ejecuta `PRAGMA foreign_keys = ON` y activa `row_factory = sqlite3.Row`. Devuelve la conexión. Si ya está abierta, devuelve la misma. |
| `transaccion()` | Gestor de contexto (`with`) **reentrante** que entrega un cursor. Si todavía no hay una conexión abierta, llama a `conectar()` automáticamente antes de continuar. |
| `cerrar()` | Cierra la conexión una sola vez. Si no hay conexión abierta, no hace nada. |

**Apertura de la conexión:** la conexión se abre bajo demanda. `transaccion()` llama a `conectar()` cuando todavía no existe una conexión abierta. No es obligatorio abrirla en el constructor de `BaseDatos`.

**Comportamiento de `transaccion()`:**

| Momento | Qué hace |
| --- | --- |
| Entrada | Si no hay conexión abierta, llama a `conectar()`. Si `_nivel == 0`, ejecuta `BEGIN` y deja `_rollback_only = False`. Luego suma 1 a `_nivel`. |
| Una excepción sale de un bloque interno | Marca `_rollback_only = True`, resta 1 a `_nivel` y relanza la excepción. La transacción completa queda invalidada. |
| Un bloque interno termina sin excepción | Solo resta 1 a `_nivel`. |
| Una excepción sale **directamente del bloque externo** | Marca `_rollback_only = True`, ejecuta `ROLLBACK` y relanza la **excepción original**. |
| El bloque externo termina sin excepción y `_rollback_only` es `False` | Ejecuta `COMMIT`. |
| El bloque externo termina sin excepción visible, pero `_rollback_only` quedó en `True` (una excepción interna fue capturada en un nivel superior) | Ejecuta `ROLLBACK` y lanza `sqlite3.DatabaseError("Transacción revertida: falló una operación interna")`. |
| Falla el `COMMIT` | Intenta `ROLLBACK` y propaga el error **original** del `COMMIT`. Si el `ROLLBACK` también falla, igual propaga el error del `COMMIT`. |
| Reinicio | Al cerrar el bloque externo, `_nivel = 0` y `_rollback_only = False` se restablecen siempre dentro de un `finally`. |

**Alcance de `_rollback_only`:**

- **Detecta** toda excepción que **sale** de un bloque `with transaccion()`, incluidas las de bloques anidados, aunque un nivel superior la capture después.
- **No detecta** una excepción capturada **dentro del mismo bloque** sin dejarla propagarse. Para `BaseDatos`, ese bloque terminó bien.
- Es una protección adicional ante errores en transacciones anidadas. No reemplaza las reglas obligatorias.

**Reglas obligatorias de integridad:**

1. Los repositorios **no capturan** excepciones de SQLite.
2. Los servicios **no capturan** excepciones dentro de bloques `with transaccion()`.
3. Toda excepción ocurrida dentro de una transacción debe propagarse hasta `BaseDatos`, saliendo del bloque `with`. Solo fuera de la transacción la capturan los menús o `main.py`.
4. Nadie llama a `conexion.commit()`, `conexion.rollback()` ni `executescript()` fuera de `BaseDatos`.

**Reglas de uso:**

- Todos los repositorios ejecutan su SQL, incluidas las lecturas, dentro de `with self._bd.transaccion() as cursor:`. Si se llaman solos, su bloque es el externo. Si se llaman dentro de una transacción de servicio, se suman a ella.
- Cuando una acción del usuario implica varias escrituras, **el servicio** abre el bloque externo (§5.3).
- Las validaciones y la revisión de permisos se hacen **antes** de abrir la transacción, siempre que sea posible.
- No se usan `SAVEPOINT` ni rollbacks parciales. Una acción del usuario se completa entera o no se aplica.

### 2.2. Repositorios [UML-Arq, D4]

**Retornos comunes:**

| Método | Retorna |
| --- | --- |
| `guardar(obj)` | El `int` del id generado (`cursor.lastrowid`, válido dentro de la misma transacción) |
| `listar()` | `list` de objetos de dominio. Si no hay datos, `[]`. |
| `buscar_por_id(id)` / `buscar_por_nombre(nombre)` | El objeto de dominio, o `None` si no existe |
| `modificar(obj)` / `desactivar(id)` | `None` |
| `guardar_historial(registro)` | El `int` del id. `registro` es un objeto `Historial`. |
| `listar_historial(solicitud_id)` | `list[Historial]` |

Reglas:

- Los repositorios **no lanzan excepciones propias** ni capturan las de SQLite.
- El servicio convierte un `None` en `ErrorNoEncontrado`.
- Los booleanos se guardan como `0`/`1` y se devuelven como `bool`. La conversión la hace el repositorio.

**Métodos por repositorio:**

| Repositorio | Dueño | Métodos |
| --- | --- | --- |
| `UsuarioRepo` (`datos/usuario_repo.py`) | Cristian | `guardar(usuario)`, `buscar_por_nombre(nombre)`, `listar()`, `modificar(usuario)`, `desactivar(id)` |
| `CategoriaRepo` (`datos/categoria_repo.py`) | Iris | `guardar(categoria)`, `listar()`, `modificar(categoria)`, `desactivar(id)`. `desactivar` cambia `activa` y no borra. |
| `SolicitudRepo` (`datos/solicitud_repo.py`) | Felipe | `guardar(solicitud)`, `listar()`, `buscar_por_id(id)`, `modificar(solicitud)`, `guardar_historial(registro)`, `listar_historial(solicitud_id)` |

### 2.3. Dominio [UML-Dom, D4, D12]

Todas las entidades reciben sus atributos en el orden de la tabla, con `id` primero (`None` para un objeto nuevo). Todos los atributos son privados y se leen con `@property`.

**`Usuario`** (`dominio/usuario.py`, Cristian)

| Atributo | Tipo |
| --- | --- |
| `id` | `int` |
| `nombre_usuario` | `str` |
| `hash_clave` | `bytes` |
| `perfil` | `str` |
| `activo` | `bool` |

**`Categoria`** (`dominio/categoria.py`, Iris)

| Atributo | Tipo |
| --- | --- |
| `id` | `int` |
| `nombre` | `str` |
| `descripcion` | `str` |
| `activa` | `bool` |

**`Solicitud`** (`dominio/solicitud.py`, Felipe)

| Atributo | Tipo | Setter |
| --- | --- | --- |
| `id` | `int` | — |
| `solicitante` | `str` | Sí |
| `descripcion` | `str` | Sí |
| `categoria_id` | `int` | Sí |
| `fecha` | `str` | — |
| `prioridad` | `str` | Sí |
| `estado` | `str` | Sí |
| `responsable_id` | `int` o `None` | Sí |
| `cancelada` | `bool` | Sí |

**`Historial`** (`dominio/solicitud.py`, Felipe)

| Atributo | Tipo |
| --- | --- |
| `id` | `int` |
| `solicitud_id` | `int` |
| `usuario_id` | `int` |
| `accion` | `str` |
| `fecha_hora` | `str` |

**`FlujoEstados`** (`dominio/flujo_estados.py`, Cristian): es una clase con el método `puede_cambiar(actual, nuevo) -> bool`.

**Fechas [D12]:** `fecha` y `fecha_hora` usan el formato `"YYYY-MM-DD HH:MM:SS"` (`datetime.now().strftime("%Y-%m-%d %H:%M:%S")`), en hora local. Siempre las genera el servicio. Nunca las escribe el usuario.

### 2.4. Servicios [UML-Arq, D5, D6, D7, D8]

**Regla de permisos [D7]:**

- **Escritura:** el servicio recibe el usuario autenticado como **último parámetro**, consulta `permisos.puede()` y lanza `ErrorPermiso` si no tiene permiso.
- **Lectura:** los métodos de lectura no reciben usuario. El acceso lo controla `MenuPrincipal` con `puede()`.

**`ServicioAuth`** (`servicios/auth.py`, Cristian). Atributo `-usuario_actual: Usuario`. Usa bcrypt.

| Método | Parámetros | Retorno / comportamiento |
| --- | --- | --- |
| `iniciar_sesion` | `nombre`, `clave` | `Usuario`. Si la clave es incorrecta o el usuario está inactivo, lanza `ErrorValidacion("Usuario o clave incorrectos")`. |
| `cerrar_sesion` | — | La llama `MenuPrincipal` con la opción "0. Cerrar sesión" (D19). |
| `proteger_clave` | `clave` | `bytes` |
| `verificar_clave` | `clave`, `hash` | `bool` |

**`Permisos`** (`servicios/permisos.py`, Cristian) [D6]: es una clase de la que `main.py` crea una sola instancia.

- `puede(usuario, accion) -> bool`.
- El Administrador puede todas las acciones. El Operador puede `gestionar_solicitudes` y `ver_reportes`.

**`ServicioUsuarios`** (`servicios/usuarios.py`, Cristian). Acción `"gestionar_usuarios"`.

| Método | Parámetros |
| --- | --- |
| `registrar` | `datos`, `actor`. `datos` es un `dict` con las claves `nombre_usuario`, `clave` y `perfil` (D5). El servicio completa `hash_clave` (con `proteger_clave`) y `activo=True`. Un nombre repetido lanza `ErrorValidacion`. |
| `listar` | — |
| `modificar` | `usuario`, `actor` |
| `desactivar` | `id`, `actor` |

El parámetro se llama `actor` para no confundirlo con el usuario que se está modificando.

**`ServicioCategorias`** (`servicios/categorias.py`, Iris). Acción `"gestionar_categorias"`.

| Método | Parámetros |
| --- | --- |
| `registrar` | `nombre`, `descripcion`, `usuario`. Un nombre repetido lanza `ErrorValidacion`. |
| `listar_activas` | — |
| `modificar` | `categoria`, `usuario` |
| `desactivar` | `id`, `usuario` |

**`ServicioSolicitudes`** (`servicios/solicitudes.py`, Felipe). Acción general `"gestionar_solicitudes"`. En `cancelar`, la acción es `"cancelar_solicitud"`.

| Método | Parámetros | Comportamiento |
| --- | --- | --- |
| `registrar` | `datos`, `usuario` | `datos` es un `dict` con `solicitante`, `descripcion`, `categoria_id` y `prioridad`. El servicio completa `fecha`, `estado="Pendiente"`, `responsable_id=None` y `cancelada=False`. Registra historial `"Creada"`. |
| `listar` | — | Lectura. Incluye las canceladas. |
| `buscar_por_id` | `id` | Lectura. Si no existe, lanza `ErrorNoEncontrado`. |
| `modificar` | `solicitud`, `usuario` | Ver §5.2. |
| `asignar_responsable` | `id`, `usuario` | Asigna como responsable al usuario autenticado (D8). |
| `cambiar_estado` | `id`, `nuevo`, `usuario` | Usa `puede_cambiar()` y exige un responsable para pasar a En proceso. |
| `cancelar` | `id`, `usuario` | Ver §5.2. |

**`ServicioReportes`** (`servicios/reportes.py`, Felipe). Lectura, calculada sobre `SolicitudRepo.listar()`.

| Método | Retorno |
| --- | --- |
| `pendientes()` | `list[Solicitud]` con las solicitudes en estado Pendiente que no están canceladas |
| `resumen_por_estado()` | `dict` `{estado: cantidad}` con los 4 estados, incluidos los que tienen 0. No cuenta las canceladas. |

### 2.5. Validadores (`utils/validadores.py`, Iris) [D17]

| Función | Retorna | Lanza `ErrorValidacion` si |
| --- | --- | --- |
| `texto_obligatorio(valor)` | El texto sin espacios al inicio ni al final (`strip`) | El texto queda vacío |
| `entero_positivo(valor)` | El valor convertido a `int` | No es un número, o es menor o igual que 0 |

### 2.6. Presentación [D18, D19]

Todos los menús son clases. Cada uno captura `ErrorValidacion`, `ErrorPermiso` y `ErrorNoEncontrado` y muestra el mensaje, de modo que un dato inválido no cierra el programa.

| Clase (archivo) | Método | Dueño |
| --- | --- | --- |
| `MenuLogin` (`menu_login.py`) | `mostrar()`. Devuelve un `Usuario`, o `None` si se elige "Salir". Pide la clave con `getpass`. | Cristian |
| `MenuPrincipal` (`menu_principal.py`) | `mostrar(usuario)` | Felipe |
| `MenuUsuarios` (`menu_usuarios.py`) | `mostrar(usuario)` | Cristian |
| `MenuCategorias` (`menu_categorias.py`) | `mostrar(usuario)` | Iris |
| `MenuSolicitudes` (`menu_solicitudes.py`) | `mostrar(usuario)` | Felipe |
| `MenuReportes` (`menu_reportes.py`) | `mostrar(usuario)` | Felipe |

**Comportamiento de los menús:**

- **`MenuPrincipal`** muestra solo las opciones que `puede()` permite. La opción **"0. Cerrar sesión"** llama a `auth.cerrar_sesion()` y retorna al login.
- **`MenuSolicitudes`** ofrece registrar, listar, buscar, modificar, tomar como responsable, cambiar estado y cancelar.
  - Los catálogos (categorías activas, prioridades y estados) se eligen de una lista numerada. El usuario nunca escribe esos textos (D15).
  - Las canceladas se muestran con la marca `[CANCELADA]` (D9).
  - Una categoría que no está entre las activas se muestra con la marca `(inactiva)` (D11).
- **`MenuReportes`** informa cuando no hay datos.

### 2.7. Flujo de `main.py` (Felipe) [D3, D19]

1. **Antes del `try` general** se declara `bd = None`.
2. Dentro del `try` general:
   1. Se crea `BaseDatos("respawn.db")` y se asigna a `bd`. Después se crean los demás objetos (§1.4).
   2. Se llama a `inicializar(bd, auth)` dentro de un `try` interno que captura **`Exception`**. Si falla:
      - El `except` muestra exactamente "No se pudo inicializar la base de datos".
      - Termina el programa sin mostrar el login, con `return` desde la función principal o con `sys.exit(1)`.
      - **No llama a `bd.cerrar()`.**
   3. Repite un ciclo:
      - `usuario = menu_login.mostrar()`.
      - Si es `None`, sale del ciclo.
      - Si no, llama a `menu_principal.mostrar(usuario)`.
3. **Captura final:** un `except sqlite3.Error` del `try` general muestra un mensaje genérico (§6).
4. **El `finally` general es el único lugar donde se cierra la conexión:** `if bd is not None: bd.cerrar()`. Se ejecuta en todos los casos, incluidos `sys.exit()` (lanza `SystemExit`) y `Ctrl+C`.

---

## 3. RELACIONES ENTRE ENTIDADES Y ESQUEMA DE BASE DE DATOS

### 3.1. Relaciones [UML-Dom]

| Relación | Multiplicidad | Etiqueta | Columna |
| --- | --- | --- | --- |
| `Categoria` → `Solicitud` | 1 a * | clasifica | `solicitudes.categoria_id` |
| `Usuario` → `Solicitud` | 0..1 a * | responsable | `solicitudes.responsable_id` (admite `NULL`) |
| `Solicitud` ◆ `Historial` (composición) | 1 a * | registra | `historial.solicitud_id` |
| `Usuario` → `Historial` | 1 a * | realiza | `historial.usuario_id` |

El solicitante no es una entidad. Es un texto dentro de `Solicitud` y no tiene cuenta [Plan §3].

### 3.2. Esquema (`datos/esquema.sql`, Cristian) [D14]

Reglas generales:

- Los nombres de columnas son idénticos a los atributos de UML-Dom.
- Todas las tablas tienen `id INTEGER PRIMARY KEY AUTOINCREMENT` y se crean con `CREATE TABLE IF NOT EXISTS`.

**`usuarios`**

| Columna | Tipo y restricciones |
| --- | --- |
| `nombre_usuario` | `TEXT NOT NULL UNIQUE` |
| `hash_clave` | `BLOB NOT NULL` |
| `perfil` | `TEXT NOT NULL CHECK (perfil IN ('Administrador','Operador'))` |
| `activo` | `INTEGER NOT NULL DEFAULT 1 CHECK (activo IN (0,1))` |

**`categorias`**

| Columna | Tipo y restricciones |
| --- | --- |
| `nombre` | `TEXT NOT NULL UNIQUE` |
| `descripcion` | `TEXT NOT NULL DEFAULT ''` |
| `activa` | `INTEGER NOT NULL DEFAULT 1 CHECK (activa IN (0,1))` |

**`solicitudes`**

| Columna | Tipo y restricciones |
| --- | --- |
| `solicitante` | `TEXT NOT NULL` |
| `descripcion` | `TEXT NOT NULL` |
| `categoria_id` | `INTEGER NOT NULL REFERENCES categorias(id)` |
| `fecha` | `TEXT NOT NULL` |
| `prioridad` | `TEXT NOT NULL CHECK (prioridad IN ('Baja','Media','Alta','Crítica'))` |
| `estado` | `TEXT NOT NULL DEFAULT 'Pendiente' CHECK (estado IN ('Pendiente','En proceso','Resuelta','Cerrada'))` |
| `responsable_id` | `INTEGER NULL REFERENCES usuarios(id)` |
| `cancelada` | `INTEGER NOT NULL DEFAULT 0 CHECK (cancelada IN (0,1))` |

**`historial`**

| Columna | Tipo y restricciones |
| --- | --- |
| `solicitud_id` | `INTEGER NOT NULL REFERENCES solicitudes(id)` |
| `usuario_id` | `INTEGER NOT NULL REFERENCES usuarios(id)` |
| `accion` | `TEXT NOT NULL` |
| `fecha_hora` | `TEXT NOT NULL` |

- Las claves foráneas no llevan `ON DELETE` ni `ON UPDATE`, porque el sistema nunca borra registros.
- Las claves foráneas están activas desde `conectar()`.

---

## 4. RESPONSABILIDADES DE CADA MÓDULO

### 4.1. Dueños de archivos [Plan §4]

| Carpeta | Cristian | Felipe | Iris |
| --- | --- | --- | --- |
| Raíz | — | `main.py`, `README.md`, `requirements.txt`, `.gitignore` | — |
| `dominio/` | `usuario.py`, `flujo_estados.py` | `solicitud.py` | `categoria.py` |
| `datos/` | `base_datos.py`, `inicializar.py`, `usuario_repo.py`, `esquema.sql` | `solicitud_repo.py` | `categoria_repo.py`, `datos_prueba.sql` |
| `servicios/` | `auth.py`, `permisos.py`, `usuarios.py` | `solicitudes.py`, `reportes.py` | `categorias.py` |
| `presentacion/` | `menu_login.py`, `menu_usuarios.py` | `menu_principal.py`, `menu_solicitudes.py`, `menu_reportes.py` | `menu_categorias.py` |
| `utils/` | `excepciones.py` | — | `validadores.py` |
| `tests/` | `test_auth.py` | `test_solicitudes.py` | `test_categorias.py` |
| `repositorio/` | — | `aportes.md` | — |

Los `__init__.py` los crea Felipe, van vacíos y nadie los edita.

### 4.2. Inicialización (`datos/inicializar.py`, Cristian; `datos_prueba.sql`, Iris) [D3, D16]

**Interfaz:** `inicializar(bd, auth)`. `main.py` la llama en cada arranque, antes del login.

**Ejecución:** todo ocurre dentro de **un único** `with bd.transaccion()`, en este orden:

1. Ejecuta `esquema.sql`.
2. Crea los usuarios de prueba que falten: `admin` (perfil Administrador) y `operador` (perfil Operador). Sus claves son ficticias, las define el equipo y se publican en el README.
3. Ejecuta `datos_prueba.sql`.

**Lector de sentencias** (no se usa `executescript()`):

1. Lee el archivo línea por línea.
2. Ignora las líneas vacías y las que empiezan con `--`.
3. Acumula las demás líneas en un búfer. Cuando `sqlite3.complete_statement(búfer)` es `True`, ejecuta la sentencia con `cursor.execute()` y vacía el búfer.
4. Al terminar el archivo, si el búfer contiene algo que no sean espacios, lanza `ValueError("Sentencia SQL incompleta al final de <archivo>")`.

**Formato obligatorio de los `.sql`:**

- Toda sentencia termina en `;`, incluida la última.
- No se escriben dos sentencias en la misma línea.
- Los comentarios van solo en líneas propias que empiezan con `--`. No se usan comentarios `/* */`.

**Idempotencia:**

| Dato | Guarda |
| --- | --- |
| Tablas | `CREATE TABLE IF NOT EXISTS` |
| Usuarios | Python consulta si existe `nombre_usuario`. Solo si no existe, genera el hash con bcrypt e inserta. Un usuario existente no se sobrescribe. |
| Categorías | `INSERT ... SELECT ... WHERE NOT EXISTS`, con la clave natural `nombre` |
| Solicitudes | `INSERT ... SELECT ... WHERE NOT EXISTS`, con la clave natural `solicitante` + `descripcion`. Las 5 descripciones de prueba son distintas entre sí. |
| Historial | `INSERT ... SELECT ... WHERE NOT EXISTS`, con la clave natural `solicitud_id` + `accion` + `fecha_hora` |

- No se usa `INSERT OR IGNORE`, porque ocultaría los errores de `CHECK` y `NOT NULL`.
- Los ids de otras tablas siempre se obtienen por subconsulta sobre la clave natural, nunca se escriben fijos.

**Contenido de `datos_prueba.sql`:**

- Las 4 categorías iniciales.
- 5 solicitudes: Pendiente sin responsable, En proceso, Resuelta, Cerrada y una cancelada.
- Cada solicitud tiene un historial coherente con su estado, con los textos de §5.3 y el formato de fecha de §2.3.

**Ante un error o una interrupción:**

- Cualquier excepción provoca un `ROLLBACK` completo y se propaga a `main.py` (§2.7).
- Si el proceso se corta de golpe, SQLite descarta la transacción no confirmada.
- La base nunca queda a medias, y la siguiente ejecución vuelve a intentarlo desde cero.

### 4.3. Documentación y repositorio [Plan §9, D21, D22, D24, D25]

| Responsable | Entregable |
| --- | --- |
| Cristian | Prueba de instalación desde cero. Diagramas de clases y arquitectura. |
| Felipe | BPMN, modelo ER, `README.md`, `requirements.txt`, `repositorio/aportes.md`, tablero y backlog. |
| Iris | Requerimientos, diagrama de casos de uso, 10 o más casos de prueba e informe PDF. |
| Todos | Su parte del informe y 2 interacciones con IA (`docs/ia_<nombre>.md`). |

**Ubicación de los entregables [D24]:**

```text
docs/
├── diagramas/
│   ├── casos_de_uso.png        (+ fuente)   Iris
│   ├── clases_dominio.png      (+ .mmd)     Cristian
│   ├── clases_arquitectura.png (+ .mmd)     Cristian
│   ├── bpmn_atencion.png       (+ fuente)   Felipe
│   └── modelo_er.png           (+ .mmd)     Felipe
├── informe/
│   └── Informe_RespawnSupport.pdf           Iris
└── backlog.md                                Felipe e Iris
```

- Cada diagrama se entrega como PNG más su archivo fuente.
- El modelo ER se hace en Mermaid (`erDiagram`) a partir de §3.2.

**Backlog [D25]:**

- El tablero se lleva en GitHub Projects, en el mismo repositorio, con las columnas Backlog, En curso, En revisión y Hecho.
- Cada historia de usuario es una issue con el formato `Como <rol> quiero <acción> para <beneficio>`, sus criterios de aceptación y etiquetas de RF, prioridad y sprint.
- `docs/backlog.md` guarda una copia de las historias para el informe.

**`.gitignore` [D21]:** incluye `venv/`, `__pycache__/`, `*.pyc`, `*.db` y `.vscode/`. Se sube antes del primer PR de Cristian o Iris.

**Ramas del Sprint 4 [D22]:**

- `desafio-felipe`, `desafio-cristian` y `desafio-iris`.
- Se crean desde `main` el jueves 17, después del último merge grupal.
- **Nunca se abre un PR desde ellas.**
- Se registran en `repositorio/aportes.md`, junto con la variante asignada a cada uno.

**Variante B [D23]:**

- Se mantiene para Felipe. Permite elegir cualquiera de los 4 estados, valida la entrada y avisa cuando no hay resultados. `pendientes()` filtra un único estado fijo, así que es un requerimiento distinto.
- El código grupal **no** incluye filtros genéricos por estado, prioridad ni categoría.
- La justificación se registra en `aportes.md`. Conviene confirmarla con el profesor.

---

## 5. REGLAS DE NEGOCIO COMPARTIDAS

### 5.1. Reglas generales [Plan §3 y §5, D7, D11, D15]

| # | Regla |
| --- | --- |
| RN1 | Hay dos perfiles con cuenta: Administrador y Operador. El Solicitante no tiene cuenta. |
| RN2 | El Administrador gestiona usuarios y categorías, atiende solicitudes y puede cancelarlas. |
| RN3 | El Operador registra, consulta y atiende solicitudes. |
| RN4 | Permisos de `puede()`: el Administrador tiene todas las acciones. El Operador tiene `gestionar_solicitudes` y `ver_reportes`. |
| RN5 | Las categorías iniciales son "PC gamer", "Periféricos", "Red" y "Cuentas". Después se pueden administrar: registrar, modificar y desactivar. |
| RN6 | Las prioridades son "Baja", "Media", "Alta" y "Crítica". |
| RN7 | Las transiciones permitidas son Pendiente → En proceso, En proceso → Resuelta, Resuelta → Cerrada y Resuelta → En proceso. Cualquier otra devuelve `False`. Cerrada es un estado final. |
| RN8 | Para pasar a En proceso se necesita un responsable. Sin responsable, se lanza `ErrorValidacion`. |
| RN9 | Cancelar marca la solicitud y no la borra (ver §5.2). |
| RN10 | Toda solicitud nueva parte en Pendiente. |
| RN11 | Cada cambio en una solicitud deja historial con quién lo hizo y cuándo, en la misma transacción (§5.3). |
| RN12 | Desactivar un usuario o una categoría cambia `activo`/`activa` y no borra el registro. |
| RN13 | No se repiten nombres de usuario ni de categoría. El servicio lo verifica antes de guardar y lanza `ErrorValidacion`. |
| RN14 | Un usuario inactivo o con la clave incorrecta no puede iniciar sesión. |
| RN15 | Los reportes no cuentan las canceladas. |
| RN16 | Al registrar o modificar una solicitud, la categoría debe estar entre las que devuelve `listar_activas()`. Las solicitudes existentes conservan su categoría aunque esta se desactive. |
| RN17 | Los permisos de escritura los revisa el servicio y los de lectura los controla el menú. |

### 5.2. Ciclo de vida de una solicitud [D8, D9, D10]

| Operación | Quién puede | Cuándo se permite | Efecto |
| --- | --- | --- | --- |
| `registrar` | Ambos perfiles | Siempre | Crea la solicitud en Pendiente, sin responsable y no cancelada. |
| `modificar` | Ambos perfiles | Si no está Cerrada ni cancelada | Cambia solo `solicitante`, `descripcion`, `categoria_id` y `prioridad`. El servicio lee la versión guardada, copia esos 4 campos y conserva el resto. |
| `asignar_responsable` | Ambos perfiles | Si no está Cerrada ni cancelada | Pone `responsable_id` igual al id del usuario autenticado. Se permite la reasignación. |
| `cambiar_estado` | Ambos perfiles | Si no está cancelada, `puede_cambiar()` lo permite y, para pasar a En proceso, hay responsable | Cambia `estado`. |
| `cancelar` | Solo el Administrador | Desde Pendiente, En proceso o Resuelta, nunca desde Cerrada | Pone `cancelada = True` sin cambiar `estado`. La solicitud queda congelada. |

- Cualquier operación no permitida lanza `ErrorValidacion`. La falta de permiso lanza `ErrorPermiso`.
- La cancelación se valida en `ServicioSolicitudes`, no en `FlujoEstados`.

### 5.3. Historial y atomicidad [D13]

| Operación | Texto de `accion` |
| --- | --- |
| `registrar` | `"Creada"` |
| `modificar` | `"Modificada"` |
| `asignar_responsable` | `"Responsable asignado"` |
| `cambiar_estado` | `"Estado: <anterior> -> <nuevo>"` |
| `cancelar` | `"Cancelada"` |

Cada operación de escritura de `ServicioSolicitudes` abre `with self._bd.transaccion():` y, dentro de ese bloque:

- Ejecuta `solicitud_repo.guardar(...)` o `solicitud_repo.modificar(...)`.
- Ejecuta `solicitud_repo.guardar_historial(Historial(...))`.

Los bloques internos de `SolicitudRepo` se suman a la transacción del servicio. Si cualquiera de las dos operaciones falla, se revierten ambas. `SolicitudRepo` no conoce otros repositorios.

---

## 6. EXCEPCIONES

**Archivo y dueño:** `utils/excepciones.py`, Cristian. Las tres clases heredan directamente de `Exception`.

| Excepción | Cuándo se usa |
| --- | --- |
| `ErrorValidacion` | Datos inválidos, texto vacío, número inválido, nombre duplicado, credenciales incorrectas o usuario inactivo (siempre con el mismo mensaje: "Usuario o clave incorrectos"), transición no permitida, falta de responsable, operación sobre una solicitud Cerrada o cancelada, categoría no activa. |
| `ErrorPermiso` | Acción no permitida para el perfil. |
| `ErrorNoEncontrado` | Id inexistente. La lanza el servicio cuando el repositorio devuelve `None`. |

**Dónde se captura cada error:**

| Capa | Qué hace |
| --- | --- |
| Repositorios | No lanzan excepciones propias ni capturan errores de SQLite. |
| Servicios | Lanzan las tres excepciones. No capturan nada dentro de un bloque de transacción. |
| Menús | Capturan las tres excepciones, siempre fuera de la transacción, y muestran el mensaje. |
| `main.py` | Durante la inicialización captura `Exception` (§2.7). En el `try` general, una captura final de `sqlite3.Error` muestra un mensaje genérico. Ahí cae también el `sqlite3.DatabaseError` de un rollback forzado (§2.1). |

---

## 7. DEPENDENCIAS ENTRE MÓDULOS

### 7.1. Módulos de Felipe hacia los de los demás

| Módulo de Felipe | Usa | Dueño |
| --- | --- | --- |
| `solicitud_repo.py` | `BaseDatos.transaccion()` y las tablas `solicitudes` e `historial` | Cristian |
| `servicios/solicitudes.py` | `BaseDatos.transaccion()`, `FlujoEstados.puede_cambiar`, `Permisos.puede`, `Usuario` (`id`) y las excepciones | Cristian |
| `servicios/solicitudes.py` | `ServicioCategorias.listar_activas()`, `texto_obligatorio` y `entero_positivo` | Iris |
| `servicios/reportes.py` | Nada externo. Usa `SolicitudRepo.listar()` | — |
| `menu_principal.py` | `Permisos.puede`, `ServicioAuth.cerrar_sesion` y `MenuUsuarios.mostrar` | Cristian |
| `menu_principal.py` | `MenuCategorias.mostrar` | Iris |
| `menu_solicitudes.py` | `ServicioCategorias.listar_activas()` | Iris |
| `menu_solicitudes.py` y `menu_reportes.py` | Las excepciones | Cristian |
| `main.py` | Todas las clases (§1.4), `inicializar(bd, auth)` y `sqlite3` | Todos |
| `test_solicitudes.py` | `BaseDatos`, `inicializar` y las categorías de prueba | Cristian e Iris |

### 7.2. Módulos de los demás hacia los de Felipe

| Módulo | Usa |
| --- | --- |
| `datos_prueba.sql` (Iris) | El esquema de `solicitudes` e `historial`, los textos de `accion` (§5.3) y el formato de fecha (§2.3) |
| Todos | `main.py`, que los instancia y conecta, los `__init__.py`, `requirements.txt` (bcrypt) y `.gitignore` |

### 7.3. Orden de construcción

1. `excepciones.py`, `esquema.sql`, la estructura del repositorio, `.gitignore` y los stubs.
2. `base_datos.py`.
3. Las entidades y los repositorios.
4. `inicializar.py` y `datos_prueba.sql`.
5. Los servicios.
6. Los menús y `main.py`, con la integración completa el martes 15.

### 7.4. Pruebas [D20]

- **Herramienta:** `unittest`. El comando es `python -m unittest discover tests`.
- **Base de datos:** cada prueba crea en `setUp` una `BaseDatos(":memory:")` y llama a `inicializar(bd, auth)`.
- **Persistencia** (`test_solicitudes`): usa un archivo temporal (`tempfile`). Cierra la base, la vuelve a abrir y verifica los datos.

---

## 8. DECISIONES TÉCNICAS D1–D25

### 8.1. Estado de las decisiones

Las 25 decisiones están **[DEFINIDO]** según la propuesta v5.

| # | Tema | Estado | Dónde se especifica |
| --- | --- | --- | --- |
| D1 | Constructores | [DEFINIDO] | §1.4 |
| D2 | Interfaz de `BaseDatos` y transacciones | [DEFINIDO] | §2.1 |
| D3 | Archivo de BD, inicialización y cierre en `main.py` | [DEFINIDO] | §2.7, §4.2 |
| D4 | Retornos de los repositorios y constructores de las entidades | [DEFINIDO] | §1.4, §2.2, §2.3 |
| D5 | Formato de `datos` | [DEFINIDO] | §2.4 |
| D6 | `Permisos` como clase | [DEFINIDO] | §2.4 |
| D7 | Dónde se revisan los permisos | [DEFINIDO] | §2.4, RN17 |
| D8 | Tomar como responsable | [DEFINIDO] | §2.4, §5.2 |
| D9 | Cancelación | [DEFINIDO] | §5.2 |
| D10 | Campos modificables | [DEFINIDO] | §5.2 |
| D11 | Categoría desactivada | [DEFINIDO] | RN16, §2.6 |
| D12 | Formato de fechas | [DEFINIDO] | §2.3 |
| D13 | Historial y atomicidad | [DEFINIDO] | §5.3 |
| D14 | Esquema de la base de datos | [DEFINIDO] | §3.2 |
| D15 | Textos y constantes del catálogo | [DEFINIDO] | §1.2 |
| D16 | Datos de prueba e idempotencia | [DEFINIDO] | §4.2 |
| D17 | Retorno de los validadores | [DEFINIDO] | §2.5 |
| D18 | Menús como clases con `mostrar` | [DEFINIDO] | §2.6 |
| D19 | Cierre de sesión y flujo de `main.py` | [DEFINIDO] | §2.6, §2.7 |
| D20 | Pruebas | [DEFINIDO] | §7.4 |
| D21 | `.gitignore` | [DEFINIDO] | §4.3 |
| D22 | Ramas del Sprint 4 | [DEFINIDO] | §4.3 |
| D23 | Variante B | [DEFINIDO] | §4.3 |
| D24 | Ubicación de los modelos y el informe | [DEFINIDO] | §4.3 |
| D25 | Historias de usuario y backlog | [DEFINIDO] | §4.3 |

### 8.2. Puntos no cubiertos por la v5 [NO CUBIERTO]

Estos puntos no aparecen en la documentación original ni en la v5. Se dejan registrados sin resolver, porque resolverlos implicaría crear decisiones nuevas.

| # | Punto | Afecta a |
| --- | --- | --- |
| NC1 | No se define el valor de retorno de los métodos de servicio que escriben (`registrar`, `modificar`, `desactivar`, `asignar_responsable`, `cambiar_estado` y `cancelar`), ni el tipo de elemento que devuelve `ServicioCategorias.listar_activas()`. RN16 y D11 suponen que se puede comparar el `categoria_id`, pero no fijan el tipo. | Felipe e Iris |
| NC2 | No existe un método para obtener un usuario por id. Los listados de solicitudes solo pueden mostrar `responsable_id`, no el nombre del responsable. | Cristian y Felipe |
| NC3 | `ServicioCategorias` solo expone `listar_activas()`. No hay forma de obtener por servicio el nombre de una categoría desactivada, así que una categoría `(inactiva)` solo se puede mostrar por su id. Tampoco se define si el menú "consultar" de categorías muestra las inactivas. | Iris y Felipe |
| NC4 | No se define respecto de qué ruta lee `inicializar()` los archivos `.sql`: el directorio de trabajo o la ubicación de `inicializar.py`. Esto afecta la ejecución desde la raíz y las pruebas. | Cristian |
| NC5 | La v5 define una captura final de `sqlite3.Error` en `main.py`, pero no dice si, después de un error de SQLite durante el uso normal (por ejemplo, el `sqlite3.DatabaseError` de un rollback forzado), el programa vuelve al menú o termina. Como la captura está en el `try` general, hoy el programa termina. | Felipe |

---

## 9. RIESGOS DE INCOMPATIBILIDAD Y SU MITIGACIÓN

| # | Riesgo | Mitigación acordada |
| --- | --- | --- |
| R1 | Textos que no calzan (tildes o mayúsculas) | Constantes únicas (§1.2), `CHECK` en el esquema (§3.2) y selección por lista numerada en los menús. |
| R2 | Stubs que esconden errores | Interfaces fijadas (§2). Volver a ejecutar las pruebas después de cada merge. |
| R3 | Cambio de tipo en `listar_activas()` | Pendiente de NC1. |
| R4 | Constructores incompatibles | Firmas fijadas (§1.4). |
| R5 | Transacciones parciales | Transacción reentrante con `_rollback_only` (§2.1) y operaciones del servicio en un solo bloque (§5.3). |
| R6 | Claves foráneas al inicializar | Orden fijo, una sola transacción y referencias por subconsulta (§4.2). |
| R7 | Esquema distinto de las entidades | Columnas idénticas a UML-Dom (§3.2). |
| R8 | Permisos duplicados u omitidos | RN17 y firmas con usuario (§2.4). |
| R9 | Firmas de menú distintas | Todos usan `mostrar(usuario)` (§2.6). |
| R10 | Integración tardía | Orden de construcción (§7.3). `base_datos.py` va primero. |
| R11 | Ramas que divergen | Regla de dueño único (§1.2). |
| R12 | Archivos generados en el repositorio | `.gitignore` (§4.3). |
| R13 | Contribuciones no atribuidas | Configurar `user.email` con el correo de la cuenta de GitHub [Guías]. |
| R14 | Ramas individuales mezcladas con `main` | Nombres fijos y prohibición de PR desde ellas (§4.3). |
| R15 | Una excepción capturada dentro del mismo bloque de transacción produce un `COMMIT` parcial | Reglas obligatorias 1 a 3 (§2.1). `_rollback_only` solo protege los niveles anidados. |
| R16 | Un error de SQLite durante el uso normal sale de los menús, porque estos solo capturan las tres excepciones propias, y llega a la captura final de `main.py` | Mensaje genérico (§6). Si el programa debe continuar o terminar después de ese error está pendiente (NC5). |

---

## 10. INCONSISTENCIAS DOCUMENTALES Y ACTUALIZACIONES PENDIENTES

### 10.1. Estado de las inconsistencias detectadas en el borrador

| # | Inconsistencia | Estado |
| --- | --- | --- |
| I1 | Nombres de los métodos de menú | Resuelta por D18 (todos `mostrar`) |
| I2 | `Permisos` como clase o como función | Resuelta por D6 (clase) |
| I3 | Servicios sin flecha hacia `Permisos` | Resuelta por D1 y D7 |
| I4 | Servicios que revisan permisos sin recibir el usuario | Resuelta por D7 |
| I5 | Cerrar sesión sin relación con `ServicioAuth` | Resuelta por D1 y D19 |
| I6 | "Tomar como responsable" sin método | Resuelta por D8 (`asignar_responsable`) |
| I7 | `excepciones.py` y `validadores.py` no aparecen en el UML | **Sin resolver.** Ninguna decisión lo aborda. Se incluye en §10.2 como actualización sugerida. |
| I8 | Categorías fijas frente a administrables | Resuelta por D15 y D16 (son los datos iniciales) |
| I9 | El árbol no incluye diagramas ni informe | Resuelta por D24 |
| I10 | Datos de prueba ejecutados antes de crear los usuarios | Resuelta por D16 |

### 10.2. Documentos que deben actualizarse para reflejar este contrato

| Documento | Cambios | Dueño |
| --- | --- | --- |
| UML-Arq | Agregar las flechas de §1.3 (3 servicios → `Permisos`, `MenuPrincipal` → `ServicioAuth`, `MenuSolicitudes` → `ServicioCategorias`, `ServicioSolicitudes` → `BaseDatos`). Agregar el usuario como parámetro en `ServicioUsuarios` y `ServicioCategorias`, el método `asignar_responsable`, los menús con `mostrar`, los tipos de retorno y la nota "transacción reentrante con rollback-only". Sugerido para I7: agregar las excepciones y los validadores. | Cristian |
| UML-Dom | Sin cambios de atributos. Opcional: anotar el formato de las fechas. | Cristian |
| ER | Crear a partir de §3.2. | Felipe |
| BPMN | Crear con Registrar, Tomar solicitud, Cambiar estado, Cancelar (solo el Administrador) y Registrar historial. | Felipe |
| Casos de uso | Incluir "Tomar solicitud" y "Cancelar solicitud" (solo el Administrador). | Iris |
| Plan de sprints | §5: permisos, prioridades y constantes. §6: menús con `mostrar` y "cerrar sesión". §7: interfaz y orden de `inicializar`, una sola transacción y formato de los `.sql`. §10: ramas. §12: carpetas de `docs/`. | **Dueño no definido. El equipo debe acordarlo.** |
| Guías de GitHub | Sección sobre las ramas del Sprint 4. | Felipe |
| README | Ruta de la BD, ejecución, usuarios de prueba y comando de pruebas. | Felipe |
| `repositorio/aportes.md` | Variantes asignadas y su justificación. | Felipe |

---

## 11. CIERRE DEL PROYECTO: DIFERENCIAS CON LO IMPLEMENTADO

Revisión hecha el 19 de diciembre de 2026 contra el código final de `main`. El cuerpo del contrato se conserva tal como se acordó, como evidencia de la planificación.

### 11.1. Puntos no cubiertos (§8.2) e inconsistencias (§10.1)

| # | Cómo quedó |
| --- | --- |
| NC1 | `registrar` devuelve el `int` del id nuevo en los tres servicios. `modificar`, `desactivar`, `asignar_responsable`, `cambiar_estado` y `cancelar` devuelven `None`. `listar_activas()` devuelve `list[Categoria]`. |
| NC2 | **Sigue abierto.** `UsuarioRepo` no tiene `buscar_por_id`, así que el listado muestra el responsable como `Usuario #<id>`. Queda como mejora futura. |
| NC3 | Una categoría desactivada se muestra con su id y la marca `(inactiva)`. El menú de categorías no permite editar ni reactivar categorías inactivas. |
| NC4 | Resuelto: `inicializar.py` lee los `.sql` desde su propia carpeta (`Path(__file__).resolve().parent`), por lo que funciona desde cualquier directorio. |
| NC5 | Se mantuvo el comportamiento actual: un `sqlite3.Error` durante el uso normal muestra el mensaje genérico y el programa termina. |
| I7 | Resuelto en el diagrama de clases final, que incluye `utils/excepciones.py` y `utils/validadores.py`. |

### 11.2. Cambios respecto de lo acordado

| Tema | Acordado | Implementado |
| --- | --- | --- |
| Equipo | Integrante original: Javiera | Iris (Daniela Molina) la reemplazó el 13-dic, antes de programar, con las mismas responsabilidades. |
| Regla adicional | — | `ServicioUsuarios` impide que un administrador desactive su propio usuario (Cristian). |
| `.gitignore` (D21) | `venv/`, `__pycache__/`, `*.pyc`, `*.db`, `.vscode/` | Incluye `venv/`, `.venv/`, `__pycache__/`, `*.py[cod]`, `.env`, cachés de pruebas y archivos del sistema. La base local `respawn.db` se excluye con su nombre. |
| Diagramas (D24) | `docs/diagramas/` en PNG + fuente; ER en Mermaid | Los diagramas finales están en `docs/UML/`. BPMN y ER se hicieron en draw.io. Los diagramas de clases iniciales se reemplazaron por uno nuevo, generado a partir del código final. |
| Interacciones con IA | `docs/ia_<nombre>.md` | Se documentan en el informe y en la carpeta de defensa de cada integrante. |
| Ramas `desafio-*` (D22) | Creadas el jueves 17 | Creadas desde `main` al terminar la integración. No se fusionan. |
| Plazo | Entrega sábado 19 a las 10:00 | El plazo se extendió al sábado 19 a las 23:59. |
