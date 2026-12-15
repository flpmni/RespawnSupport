PRIORIDADES = ("Baja", "Media", "Alta", "Crítica")

class Solicitud:

    def __init__(self, id, solicitante, descripcion, categoria_id, fecha,
                 prioridad, estado, responsable_id, cancelada):
        self._id = id
        self._solicitante = solicitante
        self._descripcion = descripcion
        self._categoria_id = categoria_id
        self._fecha = fecha
        self._prioridad = prioridad
        self._estado = estado
        self._responsable_id = responsable_id
        self._cancelada = cancelada
        
    @property
    def id(self):
        return self._id

    @property
    def fecha(self):
        return self._fecha

    @property
    def solicitante(self):
        return self._solicitante

    @solicitante.setter
    def solicitante(self, valor):
        self._solicitante = valor

    @property
    def descripcion(self):
        return self._descripcion

    @descripcion.setter
    def descripcion(self, valor):
        self._descripcion = valor

    @property
    def categoria_id(self):
        return self._categoria_id

    @categoria_id.setter
    def categoria_id(self, valor):
        self._categoria_id = valor

    @property
    def prioridad(self):
        return self._prioridad

    @prioridad.setter
    def prioridad(self, valor):
        self._prioridad = valor

    @property
    def estado(self):
        return self._estado

    @estado.setter
    def estado(self, valor):
        self._estado = valor

    @property
    def responsable_id(self):
        return self._responsable_id

    @responsable_id.setter
    def responsable_id(self, valor):
        self._responsable_id = valor

    @property
    def cancelada(self):
        return self._cancelada

    @cancelada.setter
    def cancelada(self, valor):
        self._cancelada = valor
        
        
class Historial:

    def __init__(self, id, solicitud_id, usuario_id, accion, fecha_hora):
        self._id = id
        self._solicitud_id = solicitud_id
        self._usuario_id = usuario_id
        self._accion = accion
        self._fecha_hora = fecha_hora

    @property
    def id(self):
        return self._id

    @property
    def solicitud_id(self):
        return self._solicitud_id

    @property
    def usuario_id(self):
        return self._usuario_id

    @property
    def accion(self):
        return self._accion

    @property
    def fecha_hora(self):
        return self._fecha_hora
    
      