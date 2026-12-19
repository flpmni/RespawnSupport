from dominio.categoria import Categoria
from utils.excepciones import ErrorNoEncontrado, ErrorPermiso, ErrorValidacion
from utils.validadores import entero_positivo


class MenuCategorias:
    def __init__(self, servicio_categorias):
        self._servicio = servicio_categorias

    def mostrar(self, usuario):
        acciones = {
            "1": self._registrar,
            "2": self._listar,
            "3": self._modificar,
            "4": self._desactivar,
        }
        while True:
            print("\n=== Gestión de categorías ===")
            print("1. Registrar categoría")
            print("2. Listar categorías activas")
            print("3. Modificar categoría")
            print("4. Desactivar categoría")
            print("0. Volver")
            opcion = input("Seleccione una opción: ").strip()
            if opcion == "0":
                return
            accion = acciones.get(opcion)
            if accion is None:
                print("Opción no válida.")
                continue
            try:
                accion(usuario)
            except (ErrorValidacion, ErrorPermiso, ErrorNoEncontrado) as error:
                print(f"Error: {error}")

    def _registrar(self, usuario):
        nombre = input("Nombre de la categoría: ").strip()
        descripcion = input("Descripción (opcional): ").strip()
        nuevo_id = self._servicio.registrar(nombre, descripcion, usuario)
        print(f"Categoría '{nombre}' registrada con id {nuevo_id}.")

    def _mostrar_activas(self):
        categorias = self._servicio.listar_activas()
        if not categorias:
            print("No hay categorías activas.")
            return []
        print(f"\n{'Id':<6}{'Categoría':<26}Descripción")
        for categoria in categorias:
            descripcion = categoria.descripcion or "Sin descripción"
            print(f"{categoria.id:<6}{categoria.nombre:<25} {descripcion}")
        return categorias

    def _listar(self, usuario):
        self._mostrar_activas()

    def _seleccionar(self, accion):
        categorias = self._mostrar_activas()
        if not categorias:
            return None
        entrada = input(f"Id de la categoría a {accion} (0 para volver): ").strip()
        if entrada == "0":
            return None
        elegido = entero_positivo(entrada)
        for categoria in categorias:
            if categoria.id == elegido:
                return categoria
        raise ErrorNoEncontrado(f"No hay una categoría activa con id {elegido}.")

    def _modificar(self, usuario):
        actual = self._seleccionar("modificar")
        if actual is None:
            return
        print("Pulse Enter para conservar el valor actual.")
        nombre = input(f"Nombre [{actual.nombre}]: ").strip() or actual.nombre
        descripcion = input(
            f"Descripción [{actual.descripcion}] (- para borrarla): "
        ).strip()
        if descripcion == "-":
            descripcion = ""
        elif not descripcion:
            descripcion = actual.descripcion
        if nombre == actual.nombre and descripcion == actual.descripcion:
            print("No se realizaron cambios.")
            return
       
        editada = Categoria(actual.id, nombre, descripcion, actual.activa)
        self._servicio.modificar(editada, usuario)
        print("Categoría modificada correctamente.")

    def _desactivar(self, usuario):
        actual = self._seleccionar("desactivar")
        if actual is None:
            return
        confirmacion = input(
            f"¿Desactivar la categoría '{actual.nombre}'? (s/n): "
        ).strip().lower()
        if confirmacion not in ("s", "si", "sí"):
            print("Operación cancelada.")
            return
        self._servicio.desactivar(actual.id, usuario)
        print("Categoría desactivada. Las solicitudes anteriores conservan su referencia.")
