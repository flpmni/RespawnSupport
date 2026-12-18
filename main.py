import sqlite3

from datos.base_datos import BaseDatos
from datos.inicializar import inicializar
from datos.usuario_repo import UsuarioRepo
from datos.categoria_repo import CategoriaRepo
from datos.solicitud_repo import SolicitudRepo
from dominio.flujo_estados import FlujoEstados
from servicios.auth import ServicioAuth
from servicios.permisos import Permisos
from servicios.usuarios import ServicioUsuarios
from servicios.categorias import ServicioCategorias
from servicios.solicitudes import ServicioSolicitudes
from servicios.reportes import ServicioReportes
from presentacion.menu_login import MenuLogin
from presentacion.menu_usuarios import MenuUsuarios
from presentacion.menu_categorias import MenuCategorias
from presentacion.menu_solicitudes import MenuSolicitudes
from presentacion.menu_reportes import MenuReportes
from presentacion.menu_principal import MenuPrincipal

RUTA_BD = "respawn.db"


def main():
    bd = None
    try:
        bd = BaseDatos(RUTA_BD)

        usuario_repo = UsuarioRepo(bd)
        categoria_repo = CategoriaRepo(bd)
        solicitud_repo = SolicitudRepo(bd)

        auth = ServicioAuth(usuario_repo)
        permisos = Permisos()
        flujo_estados = FlujoEstados()
        servicio_usuarios = ServicioUsuarios(usuario_repo, auth, permisos)
        servicio_categorias = ServicioCategorias(categoria_repo, permisos)
        servicio_solicitudes = ServicioSolicitudes(
            solicitud_repo, flujo_estados, servicio_categorias, permisos, bd
        )
        servicio_reportes = ServicioReportes(solicitud_repo)

        menu_login = MenuLogin(auth)
        menu_usuarios = MenuUsuarios(servicio_usuarios)
        menu_categorias = MenuCategorias(servicio_categorias)
        menu_solicitudes = MenuSolicitudes(servicio_solicitudes, servicio_categorias)
        menu_reportes = MenuReportes(servicio_reportes)
        menu_principal = MenuPrincipal(
            permisos, auth, menu_usuarios, menu_categorias, menu_solicitudes, menu_reportes
        )

        try:
            inicializar(bd, auth)
        except Exception:
            print("No se pudo inicializar la base de datos")
            return

        while True:
            usuario = menu_login.mostrar()
            if usuario is None:
                break
            menu_principal.mostrar(usuario)

        print("Hasta pronto.")
    except sqlite3.Error:
        print("Ocurrió un error en la base de datos. El programa se cerrará.")
    except KeyboardInterrupt:
        print("\nPrograma interrumpido.")
    finally:
        if bd is not None:
            bd.cerrar()


if __name__ == "__main__":
    main()