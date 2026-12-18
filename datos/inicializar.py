
from __future__ import annotations

import sqlite3
from dataclasses import dataclass
from pathlib import Path
from typing import Protocol

from dominio.usuario import PERFIL_ADMINISTRADOR, PERFIL_OPERADOR

_CARPETA_DATOS = Path(__file__).resolve().parent
ESQUEMA_SQL = _CARPETA_DATOS / "esquema.sql"
DATOS_PRUEBA_SQL = _CARPETA_DATOS / "datos_prueba.sql"


class ServicioAuth(Protocol):
    def proteger_clave(self, clave: str) -> bytes: ...


class ProveedorBD(Protocol):
    def transaccion(self): ...


@dataclass(frozen=True)
class CredencialInicial:
    nombre_usuario: str
    clave: str
    perfil: str


USUARIOS_DE_PRUEBA: tuple[CredencialInicial, ...] = (
    CredencialInicial("admin", "admin123", PERFIL_ADMINISTRADOR),
    CredencialInicial("operador", "operador123", PERFIL_OPERADOR),
)


class InicializadorBaseDatos:

    def __init__(
        self,
        bd: ProveedorBD,
        auth: ServicioAuth,
        esquema_sql: Path = ESQUEMA_SQL,
        datos_prueba_sql: Path = DATOS_PRUEBA_SQL,
        usuarios_prueba: tuple[CredencialInicial, ...] = USUARIOS_DE_PRUEBA,
    ) -> None:
        self._bd = bd
        self._auth = auth
        self._esquema_sql = Path(esquema_sql)
        self._datos_prueba_sql = Path(datos_prueba_sql)
        self._usuarios_prueba = usuarios_prueba

    def ejecutar(self) -> None:
        with self._bd.transaccion() as cursor:
            self._ejecutar_archivo(cursor, self._esquema_sql)
            self._crear_usuarios_de_prueba(cursor)
            self._ejecutar_archivo(cursor, self._datos_prueba_sql)

    def _crear_usuarios_de_prueba(self, cursor: sqlite3.Cursor) -> None:
        for credencial in self._usuarios_prueba:
            cursor.execute(
                "SELECT 1 FROM usuarios WHERE nombre_usuario = ?",
                (credencial.nombre_usuario,),
            )
            if cursor.fetchone() is None:
                hash_clave = self._auth.proteger_clave(credencial.clave)
                cursor.execute(
                    "INSERT INTO usuarios (nombre_usuario, hash_clave, perfil, activo) "
                    "VALUES (?, ?, ?, 1)",
                    (credencial.nombre_usuario, hash_clave, credencial.perfil),
                )

    @staticmethod
    def _ejecutar_archivo(cursor: sqlite3.Cursor, ruta: Path) -> None:
        ruta = Path(ruta)
        if not ruta.is_file():
            raise FileNotFoundError(f"No se encontró el archivo SQL requerido: {ruta}")

        fragmentos: list[str] = []
        with ruta.open("r", encoding="utf-8-sig") as archivo:
            for linea in archivo:
                if not linea.strip() or linea.lstrip().startswith("--"):
                    continue
                fragmentos.append(linea)
                sentencia = "".join(fragmentos)
                if sqlite3.complete_statement(sentencia):
                    cursor.execute(sentencia)
                    fragmentos.clear()

        if "".join(fragmentos).strip():
            raise ValueError(f"Sentencia SQL incompleta al final de {ruta.name}")


def inicializar(bd: ProveedorBD, auth: ServicioAuth) -> None:
    InicializadorBaseDatos(bd, auth).ejecutar()