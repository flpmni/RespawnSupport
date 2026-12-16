import bcrypt

from utils.excepciones import ErrorValidacion

# bcrypt solo procesa los primeros 72 bytes de una clave. Las versiones nuevas de la
# librería lanzan ValueError si se supera; se controla aquí para que el comportamiento
# sea el mismo en cualquier versión y el usuario reciba un mensaje claro.
_MAX_BYTES_CLAVE = 72

_MENSAJE_CREDENCIALES = "Usuario o clave incorrectos"


class ServicioAuth:
    def __init__(self, usuario_repo):
        self._usuario_repo = usuario_repo
        self._usuario_actual = None
        self._hash_ficticio = None

    def iniciar_sesion(self, nombre, clave):
        usuario = self._usuario_repo.buscar_por_nombre(nombre)
        hash_clave = usuario.hash_clave if usuario is not None else self._obtener_hash_ficticio()
        clave_correcta = self.verificar_clave(clave, hash_clave)
        if usuario is None or not usuario.activo or not clave_correcta:
            raise ErrorValidacion(_MENSAJE_CREDENCIALES)
        self._usuario_actual = usuario
        return usuario

    def cerrar_sesion(self):
        self._usuario_actual = None

    def proteger_clave(self, clave):
        datos = self._a_bytes(clave)
        if datos is None:
            raise ErrorValidacion("La clave debe ser un texto")
        if len(datos) > _MAX_BYTES_CLAVE:
            raise ErrorValidacion(f"La clave no puede superar {_MAX_BYTES_CLAVE} bytes")
        return bcrypt.hashpw(datos, bcrypt.gensalt())

    def verificar_clave(self, clave, hash):
        datos = self._a_bytes(clave)
        if datos is None or len(datos) > _MAX_BYTES_CLAVE:
            return False
        try:
            return bcrypt.checkpw(datos, hash)
        except (ValueError, TypeError):
            # Hash dañado o de tipo incorrecto: nunca puede coincidir.
            return False

    def _obtener_hash_ficticio(self):
        if self._hash_ficticio is None:
            self._hash_ficticio = bcrypt.hashpw(b"clave-ficticia", bcrypt.gensalt())
        return self._hash_ficticio

    @staticmethod
    def _a_bytes(clave):
        if not isinstance(clave, str):
            return None
        return clave.encode("utf-8")