

import getpass

from dominio.usuario import PERFILES
from utils.excepciones import ErrorNoEncontrado, ErrorPermiso, ErrorValidacion


class MenuUsuarios:
    def __init__(self, servicio_usuarios):
        self._servicio = servicio_usuarios

    def mostrar(self, usuario):
        acciones = {
            "1": self._registrar,
            "2": self._listar,
            "3": self._modificar,
            "4": self._desactivar,
        }
        while True:
            print("\n=== Gestión de usuarios ===")
            print("1. Registrar usuario")
            print("2. Listar usuarios")
            print("3. Modificar usuario")
            print("4. Desactivar usuario")
            print("5. Volver")
            opcion = input("Seleccione una opción: ").strip()

            if opcion == "5":
                return
            accion = acciones.get(opcion)
            if accion is None:
                print("Opción no válida.")
                continue
            try:
                accion(usuario)
            except (ErrorValidacion, ErrorPermiso, ErrorNoEncontrado) as error:
                print(f"Error: {error}")


    def _registrar(self, actor):
        nombre = input("Nombre de usuario: ").strip()
        clave = getpass.getpass("Clave: ")
        repetida = getpass.getpass("Repita la clave: ")
        if clave != repetida:
            print("Error: las claves no coinciden.")
            return
        perfil = self._elegir_perfil()
        datos = {"nombre_usuario": nombre, "clave": clave, "perfil": perfil}
        id_nuevo = self._servicio.registrar(datos, actor)
        print(f"Usuario '{nombre}' registrado con id {id_nuevo}.")

    def _listar(self, actor):
        usuarios = self._servicio.listar()
        if not usuarios:
            print("No hay usuarios registrados.")
            return
        self._imprimir_tabla(usuarios)

    def _modificar(self, actor):
        usuarios = self._servicio.listar()
        if not usuarios:
            print("No hay usuarios registrados.")
            return
        self._imprimir_tabla(usuarios)
        id_usuario = self._pedir_id("Id del usuario a modificar: ")
        objetivo = self._buscar(usuarios, id_usuario)
        if objetivo is None:
            return

        nuevo_perfil = self._elegir_perfil(actual=objetivo.perfil)
        nuevo_activo = self._elegir_estado(actual=objetivo.activo)
        if nuevo_perfil == objetivo.perfil and nuevo_activo == objetivo.activo:
            print("No se realizaron cambios.")
            return

        objetivo.perfil = nuevo_perfil
        objetivo.activo = nuevo_activo
        self._servicio.modificar(objetivo, actor)
        print("Usuario modificado correctamente.")

    def _desactivar(self, actor):
        usuarios = self._servicio.listar()
        if not usuarios:
            print("No hay usuarios registrados.")
            return
        self._imprimir_tabla(usuarios)
        id_usuario = self._pedir_id("Id del usuario a desactivar: ")
        objetivo = self._buscar(usuarios, id_usuario)
        if objetivo is None:
            return
        if not objetivo.activo:
            print("El usuario ya está inactivo.")
            return

        confirmacion = input(
            f"¿Desactivar al usuario '{objetivo.nombre_usuario}'? (s/n): "
        ).strip().lower()
        if confirmacion not in ("s", "si", "sí"):
            print("Operación cancelada.")
            return
        self._servicio.desactivar(objetivo.id, actor)
        print("Usuario desactivado correctamente.")

    @staticmethod
    def _imprimir_tabla(usuarios):
        print(f"\n{'Id':<5}{'Usuario':<24}{'Perfil':<16}Estado")
        for u in usuarios:
            estado = "Activo" if u.activo else "Inactivo"
            print(f"{u.id:<5}{u.nombre_usuario:<24}{u.perfil:<16}{estado}")

    @staticmethod
    def _a_entero(texto):
        try:
            return int(texto.strip())
        except ValueError:
            raise ErrorValidacion("Debe ingresar un número válido") from None

    def _pedir_id(self, mensaje):
        numero = self._a_entero(input(mensaje))
        if numero <= 0:
            raise ErrorValidacion("El id debe ser un número entero positivo")
        return numero

    @staticmethod
    def _buscar(usuarios, id_usuario):
        for u in usuarios:
            if u.id == id_usuario:
                return u
        print(f"Error: No existe un usuario con id {id_usuario}")
        return None

    def _elegir_perfil(self, actual=None):
        print("Perfiles:")
        for numero, perfil in enumerate(PERFILES, start=1):
            print(f"  {numero}. {perfil}")
        mensaje = "Perfil: "
        if actual is not None:
            mensaje = f"Perfil (Enter para mantener '{actual}'): "
        entrada = input(mensaje).strip()
        if entrada == "" and actual is not None:
            return actual
        numero = self._a_entero(entrada)
        if not 1 <= numero <= len(PERFILES):
            raise ErrorValidacion("El perfil seleccionado no es válido")
        return PERFILES[numero - 1]

    def _elegir_estado(self, actual):
        print("Estados:\n  1. Activo\n  2. Inactivo")
        etiqueta = "Activo" if actual else "Inactivo"
        entrada = input(f"Estado (Enter para mantener '{etiqueta}'): ").strip()
        if entrada == "":
            return actual
        numero = self._a_entero(entrada)
        if numero not in (1, 2):
            raise ErrorValidacion("El estado seleccionado no es válido")
        return numero == 1