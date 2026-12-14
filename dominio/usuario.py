
PERFIL_ADMINISTRADOR = "Administrador"
PERFIL_OPERADOR = "Operador"
PERFILES = (PERFIL_ADMINISTRADOR, PERFIL_OPERADOR)


class Usuario:
    #clase usuario 

    def __init__(self, id, nombre_usuario, hash_clave, perfil, activo):
        self._id = id
        self._nombre_usuario = nombre_usuario
        self._hash_clave = hash_clave
        self._perfil = perfil
        self._activo = activo

    @property
    def id(self):
        return self._id

    @property
    def nombre_usuario(self):
        return self._nombre_usuario

    @property
    def hash_clave(self):
        return self._hash_clave

    @property
    def perfil(self):
        return self._perfil

    @perfil.setter
    def perfil(self, valor):
        self._perfil = valor

    @property
    def activo(self):
        return self._activo

    @activo.setter
    def activo(self, valor):
        self._activo = valor

    def __repr__(self):

        return (
            f"Usuario(id={self._id!r}, nombre_usuario={self._nombre_usuario!r}, "
            f"perfil={self._perfil!r}, activo={self._activo!r})"
        )