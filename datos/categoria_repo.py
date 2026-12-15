from dominio.categoria import Categoria

class CategoriaRepo:
    def __init__(self, bd):
        self._bd = bd

    def guardar(self, categoria):
        with self._bd.transaccion() as cursor:
            cursor.execute(
                "INSERT INTO categorias (nombre, descripcion, activa) "
                "VALUES (?, ?, ?)",
                (
                    categoria.nombre, 
                    categoria.descripcion,
                    int(categoria.activa)
                ),
            )
            return cursor.lastrowid

    def listar(self):
        with self._bd.transaccion() as cursor:
            cursor.execute(
                "SELECT id, nombre, descripcion, activa "
                "FROM categorias ORDER BY id"
            )
            filas = cursor.fetchall()
        return [self._a_categoria(fila) for fila in filas]

    def modificar(self, categoria):
        with self._bd.transaccion() as cursor:
            cursor.execute(
                "UPDATE categorias SET nombre = ?, descripcion = ?, activa = ? "
                "WHERE id = ?",
                (
                    categoria.nombre, 
                    categoria.descripcion, 
                    int(categoria.activa), 
                    categoria.id
                ),
            )

    def desactivar(self, id):
        with self._bd.transaccion() as cursor:
            cursor.execute(
                "UPDATE categorias SET activa = 0 WHERE id = ?", 
                (id,),
            )

    @staticmethod
    def _a_categoria(fila):
        return Categoria(
            fila["id"],
            fila["nombre"],
            fila["descripcion"],
            bool(fila["activa"]),
        )