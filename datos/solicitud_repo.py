from dominio.solicitud import Solicitud, Historial


class SolicitudRepo:

    def __init__(self, bd):
        self._bd = bd

    def guardar(self, solicitud):
        with self._bd.transaccion() as cursor:
            cursor.execute(
                "INSERT INTO solicitudes (solicitante, descripcion, categoria_id, fecha, "
                "prioridad, estado, responsable_id, cancelada) "
                "VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                (
                    solicitud.solicitante,
                    solicitud.descripcion,
                    solicitud.categoria_id,
                    solicitud.fecha,
                    solicitud.prioridad,
                    solicitud.estado,
                    solicitud.responsable_id,
                    int(solicitud.cancelada),
                ),
            )
            return cursor.lastrowid

    def _a_solicitud(self, fila):
        return Solicitud(
            fila["id"],
            fila["solicitante"],
            fila["descripcion"],
            fila["categoria_id"],
            fila["fecha"],
            fila["prioridad"],
            fila["estado"],
            fila["responsable_id"],
            bool(fila["cancelada"]),
        )

    def buscar_por_id(self, id):
        with self._bd.transaccion() as cursor:
            cursor.execute(
                "SELECT id, solicitante, descripcion, categoria_id, fecha, "
                "prioridad, estado, responsable_id, cancelada "
                "FROM solicitudes WHERE id = ?",
                (id,),
            )
            fila = cursor.fetchone()
        if fila is None:
            return None
        return self._a_solicitud(fila)

    def listar(self):
        with self._bd.transaccion() as cursor:
            cursor.execute(
                "SELECT id, solicitante, descripcion, categoria_id, fecha, "
                "prioridad, estado, responsable_id, cancelada "
                "FROM solicitudes ORDER BY id"
            )
            filas = cursor.fetchall()
        return [self._a_solicitud(fila) for fila in filas]

    def listar_por_categoria(self, categoria_id):
        with self._bd.transaccion() as cursor:
            cursor.execute(
                "SELECT id, solicitante, descripcion, categoria_id, fecha, "
                "prioridad, estado, responsable_id, cancelada "
                "FROM solicitudes WHERE categoria_id = ? ORDER BY id",
                (categoria_id,),
            )
            filas = cursor.fetchall()
        return [self._a_solicitud(fila) for fila in filas]

    def modificar(self, solicitud):
        with self._bd.transaccion() as cursor:
            cursor.execute(
                "UPDATE solicitudes SET solicitante = ?, descripcion = ?, "
                "categoria_id = ?, prioridad = ?, estado = ?, "
                "responsable_id = ?, cancelada = ? "
                "WHERE id = ?",
                (
                    solicitud.solicitante,
                    solicitud.descripcion,
                    solicitud.categoria_id,
                    solicitud.prioridad,
                    solicitud.estado,
                    solicitud.responsable_id,
                    int(solicitud.cancelada),
                    solicitud.id,
                ),
            )

    def guardar_historial(self, registro):
        with self._bd.transaccion() as cursor:
            cursor.execute(
                "INSERT INTO historial (solicitud_id, usuario_id, accion, fecha_hora) "
                "VALUES (?, ?, ?, ?)",
                (
                    registro.solicitud_id,
                    registro.usuario_id,
                    registro.accion,
                    registro.fecha_hora,
                ),
            )
            return cursor.lastrowid

    def listar_historial(self, solicitud_id):
        with self._bd.transaccion() as cursor:
            cursor.execute(
                "SELECT id, solicitud_id, usuario_id, accion, fecha_hora "
                "FROM historial WHERE solicitud_id = ? ORDER BY id",
                (solicitud_id,),
            )
            filas = cursor.fetchall()
        return [
            Historial(
                fila["id"],
                fila["solicitud_id"],
                fila["usuario_id"],
                fila["accion"],
                fila["fecha_hora"],
            )
            for fila in filas
        ]