from utils.excepciones import ErrorValidacion, ErrorPermiso, ErrorNoEncontrado


class MenuPrincipal:

    def __init__(self, permisos, auth, menu_usuarios, menu_categorias, menu_solicitudes, menu_reportes):
        self._permisos = permisos
        self._auth = auth
        self._menu_usuarios = menu_usuarios
        self._menu_categorias = menu_categorias
        self._menu_solicitudes = menu_solicitudes
        self._menu_reportes = menu_reportes

    def _opciones_disponibles(self, usuario):
        todas = [
            ("Gestionar usuarios", "gestionar_usuarios", self._menu_usuarios),
            ("Gestionar categorías", "gestionar_categorias", self._menu_categorias),
            ("Solicitudes", "gestionar_solicitudes", self._menu_solicitudes),
            ("Reportes", "ver_reportes", self._menu_reportes),
        ]
        return [(texto, menu) for texto, accion, menu in todas if self._permisos.puede(usuario, accion)]

    def mostrar(self, usuario):
        while True:
            opciones = self._opciones_disponibles(usuario)
            print("\n=== RESPAWN SUPPORT ===")
            print(f"Usuario: {usuario.nombre_usuario} ({usuario.perfil})")
            for numero, (texto, menu) in enumerate(opciones, start=1):
                print(f"{numero}. {texto}")
            print("0. Cerrar sesión")
            opcion = input("Elige una opción: ").strip()
            if opcion == "0":
                self._auth.cerrar_sesion()
                print("Sesión cerrada.")
                return
            if not opcion.isdigit() or not 1 <= int(opcion) <= len(opciones):
                print("Opción no válida.")
                continue
            texto, menu = opciones[int(opcion) - 1]
            try:
                menu.mostrar(usuario)
            except (ErrorValidacion, ErrorPermiso, ErrorNoEncontrado) as error:
                print(f"Error: {error}")