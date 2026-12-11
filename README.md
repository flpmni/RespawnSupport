# ACERCA DE RESPANWSUPPORT

Sistema de gestión de solicitudes de soporte técnico desarrollado en Python con persistencia en PostgreSQL. Permite administrar usuarios (Administrador y Operador), categorías, solicitudes, flujo de estados (`Pendiente`, `En proceso`, `Resuelta`, `Cerrada`) y reportes de gestión.

## Requisitos previos

* Python 3.10 o superior
* PostgreSQL instalado y en ejecución

## Instalación y configuración

1. **Ubícate en la carpeta del proyecto:**

   ```bash
   cd RespawnSupport
   ```

2. **Crear y activar el entorno virtual:**

   En Windows (PowerShell):

   ```powershell
   python -m venv venv
   .\venv\Scripts\Activate.ps1
   ```

   En Linux / macOS:

   ```bash
   python3 -m venv venv
   source venv/bin/activate
   ```

3. **Instalar dependencias:**

   ```bash
   pip install -r requirements.txt
   ```

4. **Configurar conexión a PostgreSQL:**

   Configura los parámetros de conexión a la base de datos en `datos/base_datos.py` (o variables de entorno, según lo que implementen) sin exponer credenciales reales en el código.

5. **Inicializar base de datos y cargar datos de prueba:**

   Con el entorno virtual activo y la base de datos creada en PostgreSQL, ejecuta `datos/inicializar.py` para aplicar `datos/esquema.sql` y cargar `datos/datos_prueba.sql` (incluyendo datos ficticios y usuarios de prueba para los perfiles Administrador y Operador)

   ```bash
   python -m datos.inicializar
   ```

   *(Si prefieren ejecutar los scripts SQL directamente con `psql`, los archivos están en `datos/esquema.sql` y `datos/datos_prueba.sql`)*

## Ejecución

Con el entorno virtual activo y la base de datos inicializada, ejecuta el programa desde `main.py`:

```bash
python main.py
```

## Usuarios de prueba (ficticios)

> Completa aquí las credenciales ficticias definidas en `datos/datos_prueba.sql`:

* **Administrador:** usuario de prueba / contraseña de prueba
* **Operador:** usuario de prueba / contraseña de prueba

## Pruebas

Ejecuta las pruebas del sistema según la estructura que implementen (por ejemplo, `pytest`).

## Integrantes

* Felipe
* Cristian
* Javiera
