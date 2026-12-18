
from __future__ import annotations

import sqlite3
from typing import Protocol

from dominio.usuario import Usuario


class ProveedorTransacciones(Protocol):
    def transaccion(self): ...


class RepositorioBase:

    def __init__(self, bd: ProveedorTransacciones) -> None:
        self._bd = bd


class UsuarioRepo(RepositorioBase):

    _COLUMNAS = "id, nombre_usuario, hash_clave, perfil, activo"

    def guardar(self, usuario: Usuario) -> int:
        with self._bd.transaccion() as cursor:
            cursor.execute(
                "INSERT INTO usuarios (nombre_usuario, hash_clave, perfil, activo) "
                "VALUES (?, ?, ?, ?)",
                self._a_parametros_insercion(usuario),
            )
            return int(cursor.lastrowid)

    def buscar_por_nombre(self, nombre: str) -> Usuario | None:
        with self._bd.transaccion() as cursor:
            cursor.execute(
                f"SELECT {self._COLUMNAS} FROM usuarios WHERE nombre_usuario = ?",
                (nombre,),
            )
            fila = cursor.fetchone()
        return self._a_usuario(fila) if fila is not None else None

    def listar(self) -> list[Usuario]:
        with self._bd.transaccion() as cursor:
            cursor.execute(f"SELECT {self._COLUMNAS} FROM usuarios ORDER BY id")
            filas = cursor.fetchall()
        return [self._a_usuario(fila) for fila in filas]

    def modificar(self, usuario: Usuario) -> None:
        with self._bd.transaccion() as cursor:
            cursor.execute(
                "UPDATE usuarios SET nombre_usuario = ?, hash_clave = ?, perfil = ?, "
                "activo = ? WHERE id = ?",
                (*self._a_parametros_insercion(usuario), usuario.id),
            )

    def desactivar(self, usuario_id: int) -> None:
        with self._bd.transaccion() as cursor:
            cursor.execute(
                "UPDATE usuarios SET activo = 0 WHERE id = ?",
                (usuario_id,),
            )

    @staticmethod
    def _a_parametros_insercion(usuario: Usuario) -> tuple[str, bytes, str, int]:
        return (
            usuario.nombre_usuario,
            bytes(usuario.hash_clave),
            usuario.perfil,
            int(usuario.activo),
        )

    @staticmethod
    def _a_usuario(fila: sqlite3.Row) -> Usuario:
        return Usuario(
            fila["id"],
            fila["nombre_usuario"],
            bytes(fila["hash_clave"]),
            fila["perfil"],
            bool(fila["activo"]),
        )