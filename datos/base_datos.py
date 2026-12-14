

from ast import Try
import sqlite3
from contextlib import contextmanager


class BaseDatos:
    #Administra la conexión SQLite y es la única clase que controla las transacciones.
    def __init__(self, ruta):
        self._ruta = ruta
        self._conexion = None
        self._nivel = 0
        self._rollback_only = False

    def conectar(self):
        #Abre la conexión única y la devuelve.
        if self._conexion is None:
            conexion = sqlite3.connect(self._ruta, isolation_level=None)
            conexion.execute("PRAGMA foreign_keys = ON")
            conexion.row_factory = sqlite3.Row
            self._conexion = conexion
        return self._conexion

    @contextmanager
    def transaccion(self):
        #Gestor de contexto reentrante que entrega un cursor.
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
            try:
                yield cursor
            except BaseException:
                # Una excepción que sale de cualquier bloque, invalid0 toda la transacción.
                self._rollback_only = True
                if es_externo:
                    self._revertir()
                raise
            if es_externo:
                self._terminar_bloque_externo()
        finally:
            cursor.close()
            self._nivel -= 1
            if es_externo:
                self._nivel = 0
                self._rollback_only = False

    def cerrar(self):
        #Cierra la conexión una sola vez. Si no hay conexión, no hace nada.
        if self._conexion is not None:
            self._conexion.close()
            self._conexion = None
            self._nivel = 0
            self._rollback_only = False

    def _terminar_bloque_externo(self):
        #Decide entre COMMIT y ROLLBACK cuando el bloque externo terminó sin excepción.
        if self._rollback_only:
            self._revertir()
            raise sqlite3.DatabaseError("Transacción revertida: falló una operación interna")
        try:
            self._conexion.execute("COMMIT")
        except BaseException:
            self._revertir()
            raise

    def _revertir(self):
        try:
            self._conexion.execute("ROLLBACK")
        except sqlite3.Error:
            pass