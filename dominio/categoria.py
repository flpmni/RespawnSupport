

class Categoria:
    def __init__(self, id, nombre, descripcion, activa):
        self._id = id
        self._nombre = nombre
        self._descripcion = descripcion
        self._activa = activa

    @property
    def id(self):
        return self._id
    
    @property
    def nombre(self):
        return self._nombre
    
    @property
    def descripcion(self):
        return self._descripcion

    @property
    def activa(self):
        return self._activa

    