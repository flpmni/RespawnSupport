from datetime import datetime

from dominio.solicitud import Solicitud, Historial, PRIORIDADES
from utils.excepciones import ErrorValidacion, ErrorPermiso, ErrorNoEncontrado
from utils.validadores import texto_obligatorio, entero_positivo


class ServicioSolicitudes:

    def __init__(self, solicitud_repo, flujo_estados, servicio_categorias, permisos, bd):
        self._solicitud_repo = solicitud_repo
        self._flujo_estados = flujo_estados
        self._servicio_categorias = servicio_categorias
        self._permisos = permisos
        self._bd = bd

    def _ahora(self):
        return datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    def _verificar_permiso(self, usuario, accion):
        if not self._permisos.puede(usuario, accion):
            raise ErrorPermiso("No tienes permiso para realizar esta acción.")

    def _verificar_editable(self, solicitud):
        if solicitud.cancelada:
            raise ErrorValidacion("La solicitud está cancelada y no se puede cambiar.")
        if solicitud.estado == "Cerrada":
            raise ErrorValidacion("La solicitud está Cerrada y no se puede cambiar.")

    def _validar_prioridad(self, prioridad):
        if prioridad not in PRIORIDADES:
            raise ErrorValidacion("La prioridad no es válida.")
        return prioridad

    def _validar_categoria(self, categoria_id, categoria_actual=None):
        categoria_id = entero_positivo(categoria_id)
        if categoria_id == categoria_actual:
            return categoria_id
        ids_activas = [categoria.id for categoria in self._servicio_categorias.listar_activas()]
        if categoria_id not in ids_activas:
            raise ErrorValidacion("La categoría no existe o no está activa.")
        return categoria_id

    def _registrar_historial(self, solicitud_id, usuario, accion):
        registro = Historial(None, solicitud_id, usuario.id, accion, self._ahora())
        self._solicitud_repo.guardar_historial(registro)

    def registrar(self, datos, usuario):
        self._verificar_permiso(usuario, "gestionar_solicitudes")
        solicitante = texto_obligatorio(datos.get("solicitante", ""))
        descripcion = texto_obligatorio(datos.get("descripcion", ""))
        categoria_id = self._validar_categoria(datos.get("categoria_id"))
        prioridad = self._validar_prioridad(datos.get("prioridad"))
        solicitud = Solicitud(
            None,
            solicitante,
            descripcion,
            categoria_id,
            self._ahora(),
            prioridad,
            "Pendiente",
            None,
            False,
        )
        with self._bd.transaccion():
            nuevo_id = self._solicitud_repo.guardar(solicitud)
            self._registrar_historial(nuevo_id, usuario, "Creada")
        return nuevo_id

    def listar(self):
        return self._solicitud_repo.listar()

    def listar_por_prioridad(self, prioridad, usuario):
        self._verificar_permiso(usuario, "gestionar_solicitudes")
        if not usuario.activo:
            raise ErrorPermiso("El usuario está inactivo.")
        prioridad = self._validar_prioridad(prioridad)
        return self._solicitud_repo.listar_por_prioridad(prioridad)

    def buscar_por_id(self, id):
        solicitud = self._solicitud_repo.buscar_por_id(id)
        if solicitud is None:
            raise ErrorNoEncontrado(f"No existe una solicitud con id {id}.")
        return solicitud

    def listar_historial(self, id):
        self.buscar_por_id(id)
        return self._solicitud_repo.listar_historial(id)

    def modificar(self, solicitud, usuario):
        self._verificar_permiso(usuario, "gestionar_solicitudes")
        guardada = self.buscar_por_id(solicitud.id)
        self._verificar_editable(guardada)
        guardada.solicitante = texto_obligatorio(solicitud.solicitante)
        guardada.descripcion = texto_obligatorio(solicitud.descripcion)
        guardada.categoria_id = self._validar_categoria(solicitud.categoria_id, guardada.categoria_id)
        guardada.prioridad = self._validar_prioridad(solicitud.prioridad)
        with self._bd.transaccion():
            self._solicitud_repo.modificar(guardada)
            self._registrar_historial(guardada.id, usuario, "Modificada")

    def asignar_responsable(self, id, usuario):
        self._verificar_permiso(usuario, "gestionar_solicitudes")
        solicitud = self.buscar_por_id(id)
        self._verificar_editable(solicitud)
        solicitud.responsable_id = usuario.id
        with self._bd.transaccion():
            self._solicitud_repo.modificar(solicitud)
            self._registrar_historial(solicitud.id, usuario, "Responsable asignado")

    def cambiar_estado(self, id, nuevo, usuario):
        self._verificar_permiso(usuario, "gestionar_solicitudes")
        solicitud = self.buscar_por_id(id)
        self._verificar_editable(solicitud)
        anterior = solicitud.estado
        if not self._flujo_estados.puede_cambiar(anterior, nuevo):
            raise ErrorValidacion(f"No se puede pasar de {anterior} a {nuevo}.")
        if nuevo == "En proceso" and solicitud.responsable_id is None:
            raise ErrorValidacion("Para pasar a En proceso la solicitud debe tener un responsable.")
        solicitud.estado = nuevo
        with self._bd.transaccion():
            self._solicitud_repo.modificar(solicitud)
            self._registrar_historial(solicitud.id, usuario, f"Estado: {anterior} -> {nuevo}")

    def cancelar(self, id, usuario):
        self._verificar_permiso(usuario, "cancelar_solicitud")
        solicitud = self.buscar_por_id(id)
        self._verificar_editable(solicitud)
        solicitud.cancelada = True
        with self._bd.transaccion():
            self._solicitud_repo.modificar(solicitud)
            self._registrar_historial(solicitud.id, usuario, "Cancelada")