
from dominio.usuario import Usuario


class UsuarioRepo:
    def __init__(self, bd):
        self._bd = bd

    def guardar(self, usuario):
        with self._bd.transaccion() as cursor:
            cursor.execute(
                "INSERT INTO usuarios (nombre_usuario, hash_clave, perfil, activo) "
                "VALUES (?, ?, ?, ?)",
                (
                    usuario.nombre_usuario,
                    usuario.hash_clave,
                    usuario.perfil,
                    int(usuario.activo),
                ),
            )
            return cursor.lastrowid

    def buscar_por_nombre(self, nombre):
        with self._bd.transaccion() as cursor:
            cursor.execute(
                "SELECT id, nombre_usuario, hash_clave, perfil, activo "
                "FROM usuarios WHERE nombre_usuario = ?",
                (nombre,),
            )
            fila = cursor.fetchone()
        return self._a_usuario(fila) if fila is not None else None

    def listar(self):
        with self._bd.transaccion() as cursor:
            cursor.execute(
                "SELECT id, nombre_usuario, hash_clave, perfil, activo "
                "FROM usuarios ORDER BY id"
            )
            filas = cursor.fetchall()
        return [self._a_usuario(fila) for fila in filas]

    def modificar(self, usuario):
        with self._bd.transaccion() as cursor:
            cursor.execute(
                "UPDATE usuarios SET nombre_usuario = ?, hash_clave = ?, perfil = ?, "
                "activo = ? WHERE id = ?",
                (
                    usuario.nombre_usuario,
                    usuario.hash_clave,
                    usuario.perfil,
                    int(usuario.activo),
                    usuario.id,
                ),
            )

    def desactivar(self, id):
        with self._bd.transaccion() as cursor:
            cursor.execute("UPDATE usuarios SET activo = 0 WHERE id = ?", (id,))

    @staticmethod
    def _a_usuario(fila):
        return Usuario(
            fila["id"],
            fila["nombre_usuario"],
            bytes(fila["hash_clave"]),
            fila["perfil"],
            bool(fila["activo"]),
        )