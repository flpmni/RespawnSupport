from dominio.categoria import Categoria
from utils.excepciones import ErrorNoEncontrado, ErrorPermiso, ErrorValidacion
from utils.validadores import entero_positivo, texto_obligatorio

ACCION = "gestionar_categorias"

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

    def registrar(self, nombre, descripcion, usuario):
        self._exigir_permiso(usuario)
        nombre = self._validar_nombre(nombre)
        descripcion = self._validar_descripcion(descripcion)
        nueva = Categoria(None, nombre, descripcion, True)
        return self._categoria_repo.guardar(nueva)

    def modificar(self, categoria, usuario):
        self._exigir_permiso(usuario)
        if not isinstance(categoria, Categoria):
            raise ErrorValidacion("Debes indicar la categoría que quieres modificar.")
        
        actual = self._obtener_por_id(categoria.id)
        nombre = self._validar_nombre(categoria.nombre, actual.id)
        descripcion = self._validar_descripcion(categoria.descripcion)
        editada = Categoria(actual.id, nombre, descripcion, actual.activa)
        self._categoria_repo.modificar(editada)

    def desactivar(self, id, usuario):
        self._exigir_permiso(usuario)
        actual = self._obtener_por_id(id)
        self._categoria_repo.desactivar(actual.id)

    def _exigir_permiso(self, usuario):
        if not self._permisos.puede(usuario, ACCION):
            raise ErrorPermiso("No tienes permiso para gestionar categorías.")

    def _obtener_por_id(self, id):
        id = entero_positivo(id)
        for categoria in self._categoria_repo.listar():
            if categoria.id == id:
                return categoria
        raise ErrorNoEncontrado(f"No existe una categoría con id {id}.")

    def _validar_nombre(self, nombre, id_actual=None):
        nombre = texto_obligatorio(nombre)
        for otra in self._categoria_repo.listar():
            if otra.id != id_actual and otra.nombre == nombre:
                raise ErrorValidacion("El nombre de la categoría ya existe.")
        return nombre

    @staticmethod
    def _validar_descripcion(descripcion):
        if not isinstance(descripcion, str):
            raise ErrorValidacion("La descripción debe ser un texto.")
        return descripcion.strip()