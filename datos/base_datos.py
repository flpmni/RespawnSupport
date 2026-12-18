
from __future__ import annotations

import sqlite3
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path


class BaseDatos:


    def __init__(self, ruta: str | Path) -> None:
        self._ruta: Path = Path(ruta)
        self._conexion: sqlite3.Connection | None = None
        self._nivel: int = 0
        self._rollback_only: bool = False

    @property
    def ruta(self) -> Path:
        return self._ruta

    @property
    def en_transaccion(self) -> bool:
        return self._nivel > 0

    def conectar(self) -> sqlite3.Connection:
        """Abre la conexión única (si no existe) y configura PRAGMAs base."""
        if self._conexion is None:
            conexion = sqlite3.connect(self._ruta, isolation_level=None)
            try:
                conexion.execute("PRAGMA foreign_keys = ON")
                conexion.row_factory = sqlite3.Row
            except BaseException:
                conexion.close()
                raise
            self._conexion = conexion
        return self._conexion\
    
    @contextmanager
    def transaccion(self) -> Iterator[sqlite3.Cursor]:
 
        conexion = self.conectar()
        cursor = conexion.cursor()
        es_externo = self._nivel == 0

        if es_externo:
            try:
                conexion.execute("BEGIN")
            except BaseException:
                cursor.close()
                raise
            self._rollback_only = False

        self._nivel += 1
        try:
            yield cursor
        except BaseException:
            self._rollback_only = True
            if es_externo:
                self._revertir()
            raise
        else:
            if es_externo:
                self._terminar_bloque_externo()
        finally:
            cursor.close()
            self._nivel -= 1
            if es_externo:
                self._resetear_estado_transaccional()

    def cerrar(self) -> None:
        if self._conexion is not None:
            try:
                self._conexion.close()
            finally:
                self._conexion = None
                self._resetear_estado_transaccional()

    def _resetear_estado_transaccional(self) -> None:
        self._nivel = 0
        self._rollback_only = False

    def _terminar_bloque_externo(self) -> None:
        if self._rollback_only:
            self._revertir()
            raise sqlite3.DatabaseError(
                "Transacción revertida: falló una operación interna"
            )
        try:
            assert self._conexion is not None
            self._conexion.execute("COMMIT")
        except BaseException:
            self._revertir()
            raise

    def _revertir(self) -> None:
        if self._conexion is None:
            return
        try:
            self._conexion.execute("ROLLBACK")
        except sqlite3.Error:
            pass