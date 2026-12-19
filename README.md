# Respawn Support

Sistema de consola para gestionar solicitudes de soporte técnico de Respawn Support, una empresa ficticia que atiende un centro de esports. Permite administrar usuarios, categorías y solicitudes, controlar el flujo de estados, guardar el historial de cada cambio y ver reportes.

Proyecto integrador de Analista Programador, INACAP Valparaíso.

## Integrantes

- Felipe: solicitudes, historial, reportes, menú principal e integración (`main.py`).
- Cristian: autenticación, usuarios, permisos, base de datos y flujo de estados.
- Iris: categorías, validadores y datos de prueba.

## Tecnologías

- Python 3.10 o superior
- SQLite (incluido en Python)
- bcrypt (hash de contraseñas)
- unittest (pruebas)

## Instalación

1. Clonar el repositorio:

```
git clone https://github.com/flpmni/RespawnSupport.git
cd RespawnSupport
```

2. Crear y activar un entorno virtual:

```
python -m venv venv
```

En Windows (PowerShell):

```
venv\Scripts\Activate.ps1
```

En Linux o macOS:

```
source venv/bin/activate
```

3. Instalar las dependencias:

```
pip install -r requirements.txt
```

## Ejecución

```
python main.py
```

La primera vez se crea el archivo `respawn.db` con las tablas, los usuarios de prueba, 4 categorías y 5 solicitudes de ejemplo. Las siguientes ejecuciones usan los datos guardados.

Para volver a los datos iniciales, borrar `respawn.db` y ejecutar de nuevo.

## Usuarios de prueba

| Usuario  | Contraseña | Perfil        |
| -------- | ----------- | ------------- |
| admin    | admin123    | Administrador |
| operador | operador123 | Operador      |

Son cuentas ficticias, solo para pruebas.

## Permisos por perfil

| Acción                                    | Administrador | Operador |
| ------------------------------------------ | ------------- | -------- |
| Gestionar usuarios                         | Sí           | No       |
| Gestionar categorías                      | Sí           | No       |
| Registrar, consultar y atender solicitudes | Sí           | Sí      |
| Cancelar solicitudes                       | Sí           | No       |
| Ver reportes                               | Sí           | Sí      |

## Pruebas

```
python -m unittest discover tests
```

Las pruebas usan una base de datos en memoria o un archivo temporal, por lo que no modifican `respawn.db`.

## Estructura del proyecto

```
RespawnSupport/
├── main.py
├── requirements.txt
├── dominio/        Entidades y flujo de estados
├── datos/          Conexión SQLite, repositorios, esquema e inicialización
├── servicios/      Reglas de negocio, autenticación y permisos
├── presentacion/   Menús de consola
├── utils/          Excepciones y validadores
├── tests/          Pruebas automatizadas
└── repositorio/    Evidencia de participación
```
