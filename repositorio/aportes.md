# Aportes de los integrantes

Evidencia de participación de cada integrante en el proyecto Respawn Support. El historial completo está en los commits y Pull Requests del repositorio: <https://github.com/flpmni/RespawnSupport>.

## Resumen de commits

Salida de `git shortlog -sn --all` al cierre del proyecto:

```text
    23  Iris Scarlett
    22  Felipe
    12  hakuuu14
     5  Hakuuu14
```

Los autores `hakuuu14` y `Hakuuu14` corresponden a Cristian Sanchez (17 commits en total). Aparecen separados porque configuró su nombre en git con mayúscula y minúscula en distintos momentos. El autor `Iris Scarlett` corresponde a Daniela Molina.

## Felipe

Rama: `felipe`

| Área         | Archivos                                                                                   |
| ------------ | ------------------------------------------------------------------------------------------ |
| Dominio      | `dominio/solicitud.py` (Solicitud, Historial, PRIORIDADES)                                 |
| Datos        | `datos/solicitud_repo.py`                                                                  |
| Servicios    | `servicios/solicitudes.py`, `servicios/reportes.py`                                        |
| Presentación | `presentacion/menu_principal.py`, `menu_solicitudes.py`, `menu_reportes.py`                |
| Integración  | `main.py`, `__init__.py` de los paquetes, `requirements.txt`, `README.md`                  |
| Pruebas      | `tests/test_solicitudes.py` (17 pruebas)                                                   |
| Diagramas    | BPMN del proceso de atención y modelo entidad-relación                                     |
| Coordinación | Plan de trabajo, contrato de integración, revisión e integración de los Pull Requests      |

Pull Requests: [#1](https://github.com/flpmni/RespawnSupport/pull/1), [#5](https://github.com/flpmni/RespawnSupport/pull/5), [#11](https://github.com/flpmni/RespawnSupport/pull/11), [#16](https://github.com/flpmni/RespawnSupport/pull/16), [#17](https://github.com/flpmni/RespawnSupport/pull/17). Además revisó e integró a `main` los Pull Requests de Cristian e Iris.

## Cristian Sanchez

Rama: `cristian`

| Área         | Archivos                                                                                              |
| ------------ | ----------------------------------------------------------------------------------------------------- |
| Dominio      | `dominio/usuario.py`, `dominio/flujo_estados.py`                                                      |
| Datos        | `datos/base_datos.py`, `datos/esquema.sql`, `datos/inicializar.py`, `datos/usuario_repo.py`           |
| Servicios    | `servicios/auth.py`, `servicios/permisos.py`, `servicios/usuarios.py`                                 |
| Presentación | `presentacion/menu_login.py`, `presentacion/menu_usuarios.py`                                         |
| Utilidades   | `utils/excepciones.py`                                                                                |
| Pruebas      | `tests/test_auth.py`                                                                                  |
| Diagramas    | UML de clases y arquitectura                                                                          |

Pull Requests: [#2](https://github.com/flpmni/RespawnSupport/pull/2), [#6](https://github.com/flpmni/RespawnSupport/pull/6), [#7](https://github.com/flpmni/RespawnSupport/pull/7), [#8](https://github.com/flpmni/RespawnSupport/pull/8), [#9](https://github.com/flpmni/RespawnSupport/pull/9), [#10](https://github.com/flpmni/RespawnSupport/pull/10), [#12](https://github.com/flpmni/RespawnSupport/pull/12). El [#7](https://github.com/flpmni/RespawnSupport/pull/7) revierte el [#6](https://github.com/flpmni/RespawnSupport/pull/6). El [#15](https://github.com/flpmni/RespawnSupport/pull/15) se cerró sin fusionar como evidencia de uso crítico de IA.

## Iris (Daniela Molina)

Rama: `iris`

| Área         | Archivos                                                             |
| ------------ | -------------------------------------------------------------------- |
| Dominio      | `dominio/categoria.py`                                               |
| Datos        | `datos/categoria_repo.py`, `datos/datos_prueba.sql`                  |
| Servicios    | `servicios/categorias.py`                                            |
| Presentación | `presentacion/menu_categorias.py`                                    |
| Utilidades   | `utils/validadores.py`                                               |
| Pruebas      | `tests/test_categorias.py` (14 pruebas)                              |
| Diagramas    | UML de casos de uso                                                  |

Pull Requests: [#3](https://github.com/flpmni/RespawnSupport/pull/3), [#4](https://github.com/flpmni/RespawnSupport/pull/4), [#13](https://github.com/flpmni/RespawnSupport/pull/13).

## Variantes del desafío individual

| Integrante | Variante                                   | Rama               |
| ---------- | ------------------------------------------ | ------------------ |
| Felipe     | B: filtrar solicitudes por estado          | `desafio-felipe`   |
| Cristian   | C: filtrar solicitudes por categoría       | `desafio-cristian` |
| Iris       | A: filtrar solicitudes por prioridad       | `desafio-iris`     |

## Cambios de equipo

Iris (Daniela Molina) se incorporó el 13 de diciembre de 2026, antes de comenzar la programación, en reemplazo de Javiera. Asumió las responsabilidades que estaban planificadas para ella (categorías, validadores y datos de prueba), por lo que todo el código de esa parte es de Iris.
