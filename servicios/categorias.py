class ServicioCategorias:

    def __init__(self, categoria_repo, permisos):
        self._categoria_repo = categoria_repo
        self._permisos = permisos

    def listar_activas(self):
        categorias = self._categoria_repo.listar()

        categorias_activas = []

        for categoria in categorias:
            if categoria.activa:
                categorias_activas.append(categoria)

        return categorias_activas