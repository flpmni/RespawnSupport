# PLAN DE TRABAJO Y SPRINTS: RESPAWN SUPPORT

> **Equipo:** Felipe Rojas, Cristian Sanchez e Iris (Daniela Molina)
> **Tecnología:** Python, SQLite y arquitectura por capas
> **Documento técnico de referencia:** `CONTRATO_DE_INTEGRACION.md`. Este plan no lo modifica. Ante cualquier duda técnica, prevalece el contrato.
> **Estado:** versión final. El plan se siguió con los ajustes de fechas descritos en la §14.

---

## ÍNDICE

1. [Objetivo general](#1-objetivo-general)
2. [Fechas del proyecto](#2-fechas-del-proyecto)
3. [Hitos y fechas límite](#3-hitos-y-fechas-límite)
4. [Sprints](#4-sprints)
5. [Resumen de actividades por integrante](#5-resumen-de-actividades-por-integrante)
6. [Rutina diaria de trabajo](#6-rutina-diaria-de-trabajo)
7. [Sincronización con GitHub](#7-sincronización-con-github)
8. [Reglas de ramas, commits y Pull Requests](#8-reglas-de-ramas-commits-y-pull-requests)
9. [Integración y revisión de código](#9-integración-y-revisión-de-código)
10. [Plan de pruebas y validación](#10-plan-de-pruebas-y-validación)
11. [Revisión del profesor y correcciones finales](#11-revisión-del-profesor-y-correcciones-finales)
12. [Parte individual: defensa y desafío](#12-parte-individual-defensa-y-desafío)
13. [Puntos pendientes de confirmación](#13-puntos-pendientes-de-confirmación)

---

## 1. OBJETIVO GENERAL

Construir, integrar, probar y documentar el sistema Respawn Support según el contrato de integración, y preparar la parte individual de cada integrante. La versión completa queda terminada el **viernes 18 de diciembre de 2026 antes de las 12:00** y se muestra al profesor **esa misma tarde**. La entrega definitiva es el **sábado 19 de diciembre de 2026 a las 10:00**.

---

## 2. FECHAS DEL PROYECTO

| Concepto | Fecha |
| --- | --- |
| Inicio | Sábado 12 de diciembre de 2026 |
| Desarrollo grupal terminado (congelamiento de `main`) | Viernes 18 de diciembre de 2026, **antes de las 12:00** |
| Parte individual (defensa escrita y desafío práctico) | Jueves 17 y viernes 18 de diciembre de 2026 |
| Revisión del proyecto con el profesor | Viernes 18 de diciembre de 2026, **en la tarde** (hora por confirmar) |
| Entrega definitiva | Sábado 19 de diciembre de 2026, **a las 10:00** |

> **Regla:** el sábado 19 **no** se desarrollan funcionalidades nuevas. Ese día solo se incorporan las observaciones del profesor, se corrigen errores y se hace la entrega definitiva.

**Restricción de horario:** Felipe tiene clases los lunes, miércoles y viernes de 18:30 a 22:30. Las tareas críticas que dependen de él (revisar y fusionar Pull Requests, e integrar) deben completarse **antes de las 18:30** esos días.

---

## 3. HITOS Y FECHAS LÍMITE

| # | Hito | Fecha límite | Responsable |
| --- | --- | --- | --- |
| H0 | Repositorio, ramas, `.gitignore`, `requirements.txt`, tablero y backlog listos. Los tres integrantes clonan y crean su rama. | Sábado 12 | Felipe (los tres para clonar) |
| H1 | `excepciones.py`, `base_datos.py` y `esquema.sql` fusionados en `main` | Domingo 13 | Cristian |
| H2 | Entidades, repositorios, `inicializar.py` y `datos_prueba.sql` fusionados en `main` | Lunes 14, antes de las 18:30 | Los tres (fusiona Felipe) |
| H3 | `validadores.py` fusionado en `main` | Martes 15 | Iris |
| H4 | Todos los servicios fusionados en `main` | Miércoles 16, antes de las 18:30 | Los tres (fusiona Felipe) |
| H5 | Menús y `main.py` integrados. El programa completo se ejecuta desde `main`. | Jueves 17 | Los tres (integra Felipe) |
| H6 | Pruebas, documentación e informe terminados. **`main` congelado con la versión completa.** | **Viernes 18, antes de las 12:00** | Los tres |
| H6b | Defensa escrita y desafío práctico de cada integrante terminados | Viernes 18 | Cada integrante |
| H6c | **Proyecto mostrado al profesor** | **Viernes 18, en la tarde** | Los tres |
| H7 | Correcciones incorporadas. **Entrega definitiva** (grupal e individual). | **Sábado 19, a las 10:00** | Los tres |

---

## 4. SPRINTS

### SPRINT 0: PREPARACIÓN Y ORGANIZACIÓN

| Inicio | Término |
| --- | --- |
| Sábado 12 de diciembre | Sábado 12 de diciembre |

#### Objetivos específicos (Sprint 0)

- Que los tres integrantes conozcan y acepten el contrato de integración.
- Dejar el repositorio, las ramas y el entorno listos para trabajar.
- Confirmar las responsabilidades de cada integrante.

#### Actividades (Sprint 0)

| Integrante | Actividad | Fecha |
| --- | --- | --- |
| Felipe | Crear la estructura de carpetas y los `__init__.py` vacíos. | Sáb 12 |
| Felipe | Subir `.gitignore` (`venv/`, `__pycache__/`, `*.pyc`, `*.db` y `.vscode/`) y `requirements.txt` (bcrypt). | Sáb 12 |
| Felipe | Crear el tablero en GitHub Projects (Backlog, En curso, En revisión y Hecho) y cargar el backlog inicial. | Sáb 12 |
| Felipe | Invitar a Cristian e Iris como colaboradores. | Sáb 12 |
| Los tres | Leer el contrato de integración completo. | Sáb 12 |
| Los tres | Clonar el repositorio, configurar `user.name` y `user.email` (el correo de su cuenta de GitHub), crear y publicar su rama personal, crear el entorno virtual e instalar las dependencias. | Sáb 12 |

#### Entregables verificables (Sprint 0)

- [ ] Estructura de carpetas y `__init__.py` en `main`.
- [ ] `.gitignore` y `requirements.txt` en `main`.
- [ ] Ramas `felipe`, `cristian` y `iris` publicadas en GitHub.
- [ ] Tablero con el backlog inicial creado.
- [ ] Los tres integrantes confirman que leyeron el contrato.

---

### SPRINT 1: BASE DE DATOS Y DOMINIO

| Inicio | Término |
| --- | --- |
| Domingo 13 de diciembre | Lunes 14 de diciembre (fusiones antes de las 18:30) |

#### Objetivos específicos (Sprint 1)

- Contar con la conexión SQLite y el esquema de la base de datos.
- Implementar las entidades del dominio y los repositorios.
- Dejar la inicialización atómica e idempotente con los datos de prueba.

#### Actividades (Sprint 1)

| Integrante | Actividad | Referencia del contrato | Fecha |
| --- | --- | --- | --- |
| Cristian | `utils/excepciones.py` (**primero**) | §6 | Dom 13 |
| Cristian | `datos/base_datos.py` (transacción reentrante con `_rollback_only`) | §2.1 | Dom 13 |
| Cristian | `datos/esquema.sql` | §3.2 | Dom 13 |
| Cristian | `dominio/usuario.py` y `dominio/flujo_estados.py` | §2.3, RN7 | Lun 14 |
| Cristian | `datos/usuario_repo.py` | §2.2 | Lun 14 |
| Cristian | `datos/inicializar.py` | §4.2 | Lun 14 |
| Felipe | `dominio/solicitud.py` (`Solicitud`, `Historial` y `PRIORIDADES`) | §2.3, §1.2 | Dom 13 |
| Felipe | `datos/solicitud_repo.py` | §2.2 | Lun 14 |
| Felipe | Revisar y fusionar los PR del Sprint 1 | §9 | Lun 14, antes de las 18:30 |
| Iris | `dominio/categoria.py` | §2.3 | Dom 13 |
| Iris | `datos/categoria_repo.py` | §2.2 | Lun 14 |
| Iris | `datos/datos_prueba.sql` | §4.2 | Lun 14 |

#### Entregables verificables (Sprint 1)

- [ ] `excepciones.py`, `base_datos.py` y `esquema.sql` fusionados en `main` el domingo 13 (H1).
- [ ] Las cuatro entidades crean objetos con los atributos del contrato.
- [ ] Los tres repositorios guardan y vuelven a leer datos.
- [ ] `inicializar(bd, auth)` se puede ejecutar dos veces sin duplicar datos.
- [ ] Todo lo anterior fusionado en `main` el lunes 14 antes de las 18:30 (H2).

> **Nota:** `inicializar()` necesita `auth.proteger_clave()`, que se implementa en el Sprint 2. Hasta entonces, Cristian puede probarlo con un stub de `ServicioAuth` en su rama.

---

### SPRINT 2: SERVICIOS Y REGLAS DE NEGOCIO

| Inicio | Término |
| --- | --- |
| Martes 15 de diciembre | Miércoles 16 de diciembre (fusiones antes de las 18:30) |

#### Objetivos específicos (Sprint 2)

- Implementar la autenticación, los permisos y la gestión de usuarios.
- Implementar los validadores y la gestión de categorías.
- Implementar las solicitudes, el historial atómico y los reportes.
- Avanzar en la documentación asignada.

#### Actividades (Sprint 2)

| Integrante | Actividad | Referencia del contrato | Fecha |
| --- | --- | --- | --- |
| Iris | `utils/validadores.py` (**primero**) | §2.5 | Mar 15 |
| Iris | `servicios/categorias.py` | §2.4 | Mar 15 – Mié 16 |
| Iris | Documento de requerimientos y diagrama de casos de uso | §4.3, §10.2 | Mar 15 – Mié 16 |
| Cristian | `servicios/auth.py` (bcrypt) | §2.4 | Mar 15 |
| Cristian | `servicios/permisos.py` | §2.4, RN4 | Mar 15 |
| Cristian | `servicios/usuarios.py` | §2.4 | Mié 16 |
| Cristian | Actualizar los diagramas de clases | §10.2 | Mié 16 |
| Felipe | `servicios/solicitudes.py` | §2.4, §5.2, §5.3 | Mar 15 – Mié 16 |
| Felipe | `servicios/reportes.py` | §2.4 | Mié 16 |
| Felipe | BPMN y modelo ER (primera versión) | §4.3, §10.2 | Mar 15 – Mié 16 |
| Felipe | Revisar y fusionar los PR del Sprint 2 | §9 | Mié 16, antes de las 18:30 |

#### Entregables verificables (Sprint 2)

- [ ] `validadores.py` fusionado el martes 15 (H3).
- [ ] Una clave incorrecta o un usuario inactivo no pueden iniciar sesión.
- [ ] `puede()` responde según RN4.
- [ ] Un nombre duplicado de usuario o de categoría lanza `ErrorValidacion`.
- [ ] Registrar o cambiar una solicitud deja historial en la misma transacción.
- [ ] Un cambio de estado no permitido se rechaza.
- [ ] Los reportes excluyen las solicitudes canceladas.
- [ ] Todos los servicios fusionados en `main` el miércoles 16 antes de las 18:30 (H4).

---

### SPRINT 3: PRESENTACIÓN E INTEGRACIÓN

| Inicio | Término |
| --- | --- |
| Jueves 17 de diciembre | **Viernes 18 de diciembre**: `main` congelado antes de las 12:00 y revisión con el profesor en la tarde |

#### Objetivos específicos (Sprint 3)

- Implementar los menús e integrar el sistema completo con `main.py`.
- Ejecutar las pruebas unitarias y generales.
- Completar la documentación y el informe.
- Preparar la parte individual de cada integrante (§12).
- Mostrar el proyecto al profesor el viernes en la tarde.

#### Actividades del jueves 17

| Integrante | Actividad | Referencia del contrato |
| --- | --- | --- |
| Cristian | `presentacion/menu_login.py` y `presentacion/menu_usuarios.py` | §2.6 |
| Cristian | `tests/test_auth.py` | §7.4, §10 |
| Iris | `presentacion/menu_categorias.py` | §2.6 |
| Iris | `tests/test_categorias.py` | §7.4, §10 |
| Felipe | `presentacion/menu_principal.py`, `menu_solicitudes.py` y `menu_reportes.py` | §2.6 |
| Felipe | `main.py` | §2.7 |
| Felipe | `tests/test_solicitudes.py` | §7.4, §10 |
| Felipe | Revisar, fusionar e integrar todos los PR del día | §9 |
| Los tres | Prueba general del sistema completo desde `main` | §10.3 |
| Cada integrante | Parte individual: avanzar la defensa escrita (§12) | — |

#### Actividades del viernes 18, en la mañana (antes de las 12:00)

| Integrante | Actividad |
| --- | --- |
| Cristian | Prueba de instalación desde cero siguiendo el README |
| Iris | Registrar 10 o más casos de prueba con su resultado obtenido |
| Iris | Armar el informe PDF con portada, índice y las partes de los tres |
| Felipe | `README.md`, versión final del BPMN y del modelo ER, y `repositorio/aportes.md` |
| Los tres | Su parte del informe y sus 2 interacciones con IA (`docs/ia_<nombre>.md`) |
| Los tres | Corregir los errores encontrados en las pruebas |
| Felipe | Fusión final y **congelamiento de `main` antes de las 12:00**. Desde ese momento, `main` solo recibe correcciones. |

#### Actividades del viernes 18, en la tarde

| Integrante | Actividad |
| --- | --- |
| Cada integrante | Parte individual: crear su rama `desafio-<nombre>` desde el `main` congelado, resolver el desafío práctico y terminar la defensa escrita (§12). |
| Los tres | **Mostrar el proyecto al profesor** y registrar sus observaciones (§11). |

#### Entregables verificables (Sprint 3)

- [ ] El programa se ejecuta con `python main.py` desde la raíz (H5).
- [ ] El Operador no ve la gestión de usuarios ni de categorías.
- [ ] Un dato inválido no cierra el programa.
- [ ] `python -m unittest discover tests` aprueba todos los casos.
- [ ] Instalación desde cero verificada.
- [ ] 10 o más casos de prueba documentados.
- [ ] BPMN, ER, casos de uso y diagramas de clases en `docs/diagramas/`.
- [ ] Informe PDF en `docs/informe/`.
- [ ] README con instrucciones y usuarios de prueba.
- [ ] **`main` congelado con la versión completa el viernes 18 antes de las 12:00 (H6).**
- [ ] Defensa escrita y desafío práctico de cada integrante terminados (H6b).
- [ ] **Proyecto mostrado al profesor el viernes 18 en la tarde (H6c).**

---

### SPRINT 4: REVISIÓN Y ENTREGA DEFINITIVA

| Inicio | Término |
| --- | --- |
| Sábado 19 de diciembre | **Sábado 19 de diciembre, a las 10:00** |

#### Objetivos específicos (Sprint 4)

- Incorporar las observaciones del profesor.
- Corregir errores puntuales.
- Hacer la entrega definitiva.

#### Actividades (Sprint 4)

| Integrante | Actividad |
| --- | --- |
| Los tres | Corregir, cada uno en sus propios archivos, las observaciones del profesor. |
| Cada integrante | Revisar y adjuntar su entrega individual: defensa escrita, código del desafío, explicación de los cambios, evidencia de ejecución y 3 casos de prueba (§12). |
| Felipe | Revisar y fusionar las correcciones. |
| Los tres | Ejecutar nuevamente todas las pruebas. |
| Felipe | Entrega definitiva antes de las 10:00. |

#### Entregables verificables (Sprint 4)

- [ ] Observaciones del profesor incorporadas, o registradas como no aplicables.
- [ ] Pruebas aprobadas después de las correcciones.
- [ ] Entregas individuales listas e identificadas con el nombre de cada estudiante.
- [ ] **Entrega definitiva realizada el sábado 19 antes de las 10:00 (H7).**

> **Prohibido el sábado 19:** desarrollar funcionalidades nuevas o cambiar interfaces del contrato.

---

## 5. RESUMEN DE ACTIVIDADES POR INTEGRANTE

| Fecha | Felipe | Cristian | Iris |
| --- | --- | --- | --- |
| Sáb 12 | Estructura del repositorio, `.gitignore`, `requirements.txt`, tablero y backlog | Clonar, configurar Git, crear su rama y el entorno | Clonar, configurar Git, crear su rama y el entorno |
| Dom 13 | `solicitud.py` | `excepciones.py`, `base_datos.py` y `esquema.sql` | `categoria.py` |
| Lun 14 | `solicitud_repo.py`. Fusiones **antes de las 18:30** | `usuario.py`, `flujo_estados.py`, `usuario_repo.py` e `inicializar.py` | `categoria_repo.py` y `datos_prueba.sql` |
| Mar 15 | `servicios/solicitudes.py`, BPMN y ER | `auth.py` y `permisos.py` | `validadores.py`, `servicios/categorias.py` y requerimientos |
| Mié 16 | `servicios/solicitudes.py` y `reportes.py`. Fusiones **antes de las 18:30** | `usuarios.py` y diagramas de clases | `servicios/categorias.py` y casos de uso |
| Jue 17 | Menús principal, de solicitudes y de reportes, `main.py`, `test_solicitudes.py` e integración. Defensa escrita. | `menu_login.py`, `menu_usuarios.py` y `test_auth.py`. Defensa escrita. | `menu_categorias.py` y `test_categorias.py`. Defensa escrita. |
| Vie 18, mañana (antes de las 12:00) | README, BPMN y ER finales, `aportes.md`, fusión final y congelamiento de `main` | Instalación desde cero | Casos de prueba e informe PDF |
| Vie 18, tarde | Desafío B (por estado) y defensa escrita. Revisión con el profesor. | Desafío C (por categoría) y defensa escrita. Revisión con el profesor. | Desafío A (por prioridad) y defensa escrita. Revisión con el profesor. |
| Sáb 19 (antes de las 10:00) | Correcciones, fusión y entrega definitiva | Correcciones en sus archivos y entrega individual | Correcciones en sus archivos y entrega individual |

---

## 6. RUTINA DIARIA DE TRABAJO

### Inicio del día

- [ ] Revisar las tareas pendientes en el tablero.
- [ ] Actualizar la rama propia con los cambios de `main` (§7).
- [ ] Confirmar las actividades del día con el equipo.

### Durante el desarrollo

- [ ] Trabajar exclusivamente en los archivos asignados.
- [ ] Respetar las interfaces del contrato.
- [ ] Hacer pruebas individuales.
- [ ] Registrar errores y bloqueos.
- [ ] Crear commits descriptivos.

### Final del día

- [ ] Verificar que el código funcione.
- [ ] Subir los cambios a la rama propia.
- [ ] Informar las tareas completadas y pendientes.
- [ ] Comunicar los bloqueos al equipo.

---

## 7. SINCRONIZACIÓN CON GITHUB

### 7.1. Al comenzar el día

```bash
git switch main
git pull origin main
git switch <rama-propia>
git pull origin <rama-propia>
git merge main --no-edit
```

Después, activar el entorno virtual:

```powershell
.\venv\Scripts\Activate.ps1
```

### 7.2. Al subir avances

```bash
git branch                 # confirmar que estás en tu rama
git status
git add <archivos>
git commit -m "<tipo>: <descripción>"
git push
```

### 7.3. Después de cada fusión en `main`

Cada integrante repite §7.1 para incorporar los cambios recién fusionados.

---

## 8. REGLAS DE RAMAS, COMMITS Y PULL REQUESTS

### 8.1. Ramas

| Rama | Uso |
| --- | --- |
| `main` | Versión integrada. **Nadie trabaja directamente en ella.** |
| `felipe`, `cristian`, `iris` | Trabajo personal de cada integrante |

### 8.2. Commits

- Un commit por cambio lógico, con un mensaje descriptivo en español.
- Formato sugerido: `<tipo>: <descripción>`. Tipos: `feat` (funcionalidad), `fix` (corrección), `test` (pruebas), `docs` (documentación).
- Ejemplo: `feat: agrega SolicitudRepo.guardar_historial`.
- No se suben `venv/`, `__pycache__/`, `*.db` ni credenciales reales.

### 8.3. Pull Requests

- Todo cambio llega a `main` **solo mediante un Pull Request** desde la rama personal.
- Cada PR modifica solo archivos de su autor, según el contrato §4.1.
- La descripción del PR indica qué archivos cambia, qué sección del contrato implementa y cómo se probó.
- **Felipe revisa y fusiona todos los Pull Requests.** Los lunes, miércoles y viernes, lo hace antes de las 18:30.

---

## 9. INTEGRACIÓN Y REVISIÓN DE CÓDIGO

### 9.1. Lista de revisión de cada PR

- [ ] Solo modifica archivos del autor.
- [ ] Las firmas, constructores y retornos coinciden con el contrato (§1.4 y §2).
- [ ] El SQL usa parámetros `?`.
- [ ] Los repositorios y servicios no capturan excepciones dentro de transacciones (§2.1).
- [ ] Los textos de estados, perfiles, prioridades y acciones son los del contrato (§1.2).
- [ ] Las pruebas del autor se ejecutan sin errores.
- [ ] No incluye archivos ignorados ni credenciales.

### 9.2. Procedimiento

1. El autor abre el PR desde su rama hacia `main`.
2. Felipe revisa el PR con la lista §9.1.
3. Si hay observaciones, el autor corrige en su rama y actualiza el mismo PR.
4. Felipe fusiona el PR.
5. Felipe ejecuta `python -m unittest discover tests` sobre `main`. Desde el Sprint 3, también ejecuta `python main.py`.
6. El equipo actualiza sus ramas (§7.3).

### 9.3. Orden de integración

Se sigue el orden de construcción del contrato (§7.3):

1. Excepciones y esquema.
2. `base_datos.py`.
3. Entidades y repositorios.
4. Inicialización y datos de prueba.
5. Servicios.
6. Menús y `main.py`.

---

## 10. PLAN DE PRUEBAS Y VALIDACIÓN

### 10.1. Pruebas unitarias (contrato §7.4)

| Archivo | Responsable | Casos mínimos | Fecha |
| --- | --- | --- | --- |
| `tests/test_auth.py` | Cristian | Acceso correcto, clave incorrecta, usuario inactivo, permiso denegado y nombre duplicado | Jue 17 |
| `tests/test_categorias.py` | Iris | Registro, nombre vacío, duplicado y desactivación | Jue 17 |
| `tests/test_solicitudes.py` | Felipe | Registro, búsqueda inexistente, transición inválida, cancelación y persistencia | Jue 17 |

- **Herramienta:** `unittest`.
- **Comando:** `python -m unittest discover tests`.
- **Base de datos de prueba:** `BaseDatos(":memory:")`. La prueba de persistencia usa un archivo temporal.

### 10.2. Casos de prueba documentados

- Responsable: Iris.
- Plazo: viernes 18, antes de las 12:00.
- Cantidad: al menos 10.
- Deben cubrir autenticación, permisos, CRUD, validaciones, reglas de negocio y persistencia.
- Cada caso registra: identificador, funcionalidad o requerimiento, datos de entrada, resultado esperado, resultado obtenido, estado (aprobado o rechazado) y observaciones.

### 10.3. Prueba general del sistema (jueves 17, los tres)

- [ ] Iniciar sesión como `admin` y como `operador`.
- [ ] Recorrer el flujo completo de una solicitud: registrar, tomar, En proceso, Resuelta y Cerrada.
- [ ] Cancelar una solicitud como Administrador y comprobar que el Operador no puede hacerlo.
- [ ] Ver los reportes y comprobar que coinciden con el listado.
- [ ] Cerrar el programa, volver a abrirlo y comprobar que los datos persisten.

### 10.4. Prueba de instalación (viernes 18, Cristian)

- [ ] Clonar el repositorio en una carpeta limpia.
- [ ] Seguir el README paso a paso.
- [ ] Ejecutar el programa y las pruebas.

---

## 11. REVISIÓN DEL PROFESOR Y CORRECCIONES FINALES

| Paso | Acción | Responsable | Fecha |
| --- | --- | --- | --- |
| 1 | Congelar `main` con la versión completa | Felipe | Viernes 18, antes de las 12:00 |
| 1b | Mostrar el proyecto al profesor | Los tres | Viernes 18, en la tarde |
| 2 | Registrar cada observación recibida en el tablero, con su responsable según el contrato §4.1 | Felipe | Viernes 18, durante la revisión |
| 3 | Corregir cada observación en la rama propia y abrir un PR | Responsable del archivo | Sábado 19, antes de las 10:00 |
| 4 | Revisar, fusionar y ejecutar todas las pruebas | Felipe | Sábado 19, antes de las 10:00 |
| 5 | Hacer la entrega definitiva | Felipe | Sábado 19, a las 10:00 |

### Criterios para el sábado 19

- Solo se corrigen errores y observaciones. No se agregan funcionalidades.
- Si una observación exige cambiar una interfaz del contrato, el equipo lo decide antes de aplicarla.

---

## 12. PARTE INDIVIDUAL: DEFENSA Y DESAFÍO

**Período:** jueves 17 y viernes 18 de diciembre. La entrega final es el sábado 19, a las 10:00, junto con la entrega grupal.

### Condiciones de la pauta (§8.2 y §9)

- Cada integrante trabaja **sin colaboración** y **sin IA generativa**.
- Puede consultar el código, el informe y la documentación del proyecto.
- El desafío se desarrolla en una rama individual que **no se fusiona con `main`**. Nunca se abre un PR desde ella (contrato §4.3).

| Integrante | Desafío | Rama |
| --- | --- | --- |
| Felipe | Variante B: consulta de solicitudes filtradas por estado | `desafio-felipe` |
| Cristian | Variante C: consulta de solicitudes filtradas por categoría | `desafio-cristian` |
| Iris | Variante A: consulta de solicitudes filtradas por prioridad | `desafio-iris` |

| Fecha | Actividad |
| --- | --- |
| Jueves 17 | Defensa escrita: responder las 4 preguntas con referencias concretas a diagramas, archivos, clases, métodos, commits o tareas. |
| Viernes 18, tarde | Crear la rama `desafio-<nombre>` desde el `main` congelado. Implementar el desafío. Terminar la defensa escrita. |
| Sábado 19, antes de las 10:00 | Revisión final y entrega individual. |

### Entregables individuales (pauta §9.2 y §10)

- [ ] Defensa escrita con las 4 preguntas.
- [ ] Código fuente del desafío en la rama individual.
- [ ] Archivos, clases y métodos modificados.
- [ ] Explicación breve de los cambios y su justificación técnica.
- [ ] Evidencia de ejecución.
- [ ] 3 casos de prueba: consulta exitosa, consulta sin resultados y entrada inválida.

---

## 13. PUNTOS PENDIENTES DE CONFIRMACIÓN

Estos puntos no se resuelven en este plan y requieren una decisión del equipo:

| # | Punto |
| --- | --- |
| P1 | **Hora de la revisión con el profesor:** el plan solo dice "viernes 18 en la tarde". Falta confirmar la hora, y si es antes de las 18:30, cuando empiezan las clases de Felipe. |
| P2 | **Fechas del contrato:** el contrato fija la integración completa para el martes 15 (§7.3) y la creación de las ramas `desafio-*` para el jueves 17, después del último merge grupal (§4.3). En este plan, la integración termina el jueves 17 y las ramas `desafio-*` se crean el viernes 18 en la tarde, desde el `main` congelado. Hay que actualizar esas dos fechas del contrato. |
| P2b | **Envío antes de las 12:00:** la versión anterior de este plan decía "enviada al profesor antes de las 12:00". Ahora las 12:00 marcan el congelamiento de `main` y el proyecto se muestra en la tarde. Falta confirmar si además hay que enviar algo al profesor antes de las 12:00. |
| P3 | **Respuesta del profesor:** no se sabe cuándo llegarán las observaciones del profesor. Eso determina cuánto tiempo real habrá para corregir antes de las 10:00 del sábado 19. |
| P4 | **Horarios:** la disponibilidad horaria de Cristian e Iris no está confirmada. Este plan solo fija los horarios límite de Felipe (antes de las 18:30 los lunes, miércoles y viernes) y los plazos de entrega. |

---

## 14. CIERRE DEL PROYECTO: CÓMO SE EJECUTÓ EL PLAN

Revisión hecha el 19 de diciembre de 2026. El cuerpo del plan se conserva como se acordó, como evidencia de la planificación.

| Tema | Planificado | Real |
| --- | --- | --- |
| Entrega definitiva | Sábado 19 a las 10:00 | El plazo se extendió al **sábado 19 a las 23:59**. |
| Sprint 1 (H1, H2) | Domingo 13 y lunes 14 | Cumplido el lunes 14: PR #1 (Felipe) y PR #2 (Cristian) fusionados. |
| Sprint 2 (H3, H4) | Martes 15 y miércoles 16 | Servicios fusionados el miércoles 16 y el jueves 17. El PR #6 de Cristian se revirtió (PR #7) y se rehízo en los PR #8 y #9. |
| Sprint 3 (H5) | Jueves 17 | Menús y `main.py` integrados el jueves 17. El trabajo de categorías de Iris se fusionó el viernes 18 por la noche. Ese día pasaron las 106 pruebas en `main`. |
| Congelamiento de `main` (H6) | Viernes 18 antes de las 12:00 | Por la extensión del plazo, el código quedó completo el viernes 18 por la noche. El sábado 19 solo se agregó documentación (README, `aportes.md`, diagramas). |
| Prueba general (§10.3) | Jueves 17 | Hecha el sábado 19 con `admin` y `operador`: flujo completo, permisos, cancelación, reportes y persistencia aprobados. |
| Uso crítico de IA | — | El PR #15 de Cristian, generado con IA, rompía 2 pruebas de `test_auth`. Se revirtió y se cerró sin fusionar, como evidencia. |
| Parte individual | Jueves 17 y viernes 18 | Cada integrante desarrolla el desafío en su rama `desafio-<nombre>`, sin IA y sin fusionarla a `main`. Se entrega con la entrega definitiva. |

### Puntos pendientes (§13)

- **P1, P2b y P3:** quedaron sin efecto con la extensión del plazo.
- **P2:** las fechas del contrato (§7.3 y D22) no se actualizaron en su cuerpo. La diferencia queda registrada en la §11 del contrato.
- **P4:** cada integrante trabajó según su disponibilidad.
