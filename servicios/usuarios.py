

from dominio.usuario import PERFILES, Usuario
from utils.excepciones import ErrorNoEncontrado, ErrorPermiso, ErrorValidacion

ACCION = "gestionar_usuarios"


class ServicioUsuarios:
    def __init__(self, usuario_repo, auth, permisos):
        self._usuario_repo = usuario_repo
        self._auth = auth
        self._permisos = permisos

    def registrar(self, datos, actor):
        self._exigir_permiso(actor)
        if not isinstance(datos, dict):
            raise ErrorValidacion("Los datos del usuario son obligatorios")
        nombre = self._texto_obligatorio(datos.get("nombre_usuario"), "El nombre de usuario")
        clave = self._clave_obligatoria(datos.get("clave"))
        perfil = datos.get("perfil")
        self._validar_perfil(perfil)

        if self._usuario_repo.buscar_por_nombre(nombre) is not None:
            raise ErrorValidacion("El nombre de usuario ya existe")

        hash_clave = self._auth.proteger_clave(clave)
        usuario = Usuario(None, nombre, hash_clave, perfil, True)
        return self._usuario_repo.guardar(usuario)

    def listar(self):
        return self._usuario_repo.listar()

    def modificar(self, usuario, actor):
        self._exigir_permiso(actor)
        if usuario is None:
            raise ErrorValidacion("El usuario a modificar es obligatorio")
        self._validar_perfil(usuario.perfil)
        if not isinstance(usuario.activo, bool):
            raise ErrorValidacion("El estado activo del usuario no es válido")

        guardado = self._obtener_por_id(usuario.id)
        if guardado.id == actor.id and not usuario.activo:
            raise ErrorValidacion("No puede desactivar su propio usuario")

        guardado.perfil = usuario.perfil
        guardado.activo = usuario.activo
        self._usuario_repo.modificar(guardado)

    def desactivar(self, id, actor):
        self._exigir_permiso(actor)
        guardado = self._obtener_por_id(id)
        if guardado.id == actor.id:
            raise ErrorValidacion("No puede desactivar su propio usuario")
        self._usuario_repo.desactivar(guardado.id)


    def _exigir_permiso(self, actor):
        if not self._permisos.puede(actor, ACCION):
            raise ErrorPermiso("No tiene permiso para gestionar usuarios")

    def _obtener_por_id(self, id):
        for usuario in self._usuario_repo.listar():
            if usuario.id == id:
                return usuario
        raise ErrorNoEncontrado(f"No existe un usuario con id {id}")

    @staticmethod
    def _texto_obligatorio(valor, etiqueta):
        if not isinstance(valor, str) or not valor.strip():
            raise ErrorValidacion(f"{etiqueta} es obligatorio")
        return valor.strip()

    @staticmethod
    def _clave_obligatoria(valor):
        if not isinstance(valor, str) or not valor.strip():
            raise ErrorValidacion("La clave es obligatoria")
        return valor

    @staticmethod
    def _validar_perfil(perfil):
        if perfil not in PERFILES:
            raise ErrorValidacion("El perfil no es válido")
