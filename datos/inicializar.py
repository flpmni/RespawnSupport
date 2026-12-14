

import sqlite3
from pathlib import Path

from dominio.usuario import PERFIL_ADMINISTRADOR, PERFIL_OPERADOR

_CARPETA_DATOS = Path(__file__).resolve().parent
ESQUEMA_SQL = _CARPETA_DATOS / "esquema.sql"
DATOS_PRUEBA_SQL = _CARPETA_DATOS / "datos_prueba.sql"

USUARIOS_DE_PRUEBA = (
    ("admin", "admin123", PERFIL_ADMINISTRADOR),
    ("operador", "operador123", PERFIL_OPERADOR),
)


def inicializar(bd, auth):
    #Crea el esquema, los usuarios de prueba y los datos de prueba.

    with bd.transaccion() as cursor:
        _ejecutar_archivo(cursor, ESQUEMA_SQL)
        _crear_usuarios_de_prueba(cursor, auth)
        _ejecutar_archivo(cursor, DATOS_PRUEBA_SQL)


def _crear_usuarios_de_prueba(cursor, auth):
    #Crea cada usuario de prueba solo si no existe; uno existente no se sobrescribe.
    for nombre_usuario, clave, perfil in USUARIOS_DE_PRUEBA:
        cursor.execute(
            "SELECT 1 FROM usuarios WHERE nombre_usuario = ?", (nombre_usuario,)
        )
        if cursor.fetchone() is None:
            hash_clave = auth.proteger_clave(clave)
            cursor.execute(
                "INSERT INTO usuarios (nombre_usuario, hash_clave, perfil, activo) "
                "VALUES (?, ?, ?, 1)",
                (nombre_usuario, hash_clave, perfil),
            )


def _ejecutar_archivo(cursor, ruta):
    #Ejecuta un archivo .sql sentencia por sentencia, sin usar executescript().
    ruta = Path(ruta)
    buffer = ""
    with open(ruta, "r", encoding="utf-8-sig") as archivo:
        for linea in archivo:
            if not linea.strip() or linea.lstrip().startswith("--"):
                continue
            buffer += linea
            if sqlite3.complete_statement(buffer):
                cursor.execute(buffer)
                buffer = ""
    if buffer.strip():
        raise ValueError(f"Sentencia SQL incompleta al final de {ruta.name}")