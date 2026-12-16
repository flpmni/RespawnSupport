from dominio.flujo_estados import ESTADOS


class ServicioReportes:

    def __init__(self, solicitud_repo):
        self._solicitud_repo = solicitud_repo

    def pendientes(self):
        return [
            solicitud
            for solicitud in self._solicitud_repo.listar()
            if solicitud.estado == "Pendiente" and not solicitud.cancelada
        ]

    def resumen_por_estado(self):
        resumen = {estado: 0 for estado in ESTADOS}
        for solicitud in self._solicitud_repo.listar():
            if not solicitud.cancelada:
                resumen[solicitud.estado] += 1
        return resumen