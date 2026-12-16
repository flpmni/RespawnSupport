"""Permisos por perfil (contrato §2.4, D6, RN4)."""

from dominio.usuario import PERFIL_ADMINISTRADOR, PERFIL_OPERADOR

ACCIONES = (
    "gestionar_usuarios",
    "gestionar_categorias",
    "gestionar_solicitudes",
    "cancelar_solicitud",
    "ver_reportes",
)

_ACCIONES_OPERADOR = frozenset({"gestionar_solicitudes", "ver_reportes"})


class Permisos:
    def puede(self, usuario, accion):
        if usuario is None or accion not in ACCIONES:
            return False
        if usuario.perfil == PERFIL_ADMINISTRADOR:
            return True
        if usuario.perfil == PERFIL_OPERADOR:
            return accion in _ACCIONES_OPERADOR
        return False