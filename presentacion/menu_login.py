 
import getpass
 
from utils.excepciones import ErrorNoEncontrado, ErrorPermiso, ErrorValidacion
 
 
class MenuLogin:
 
    def __init__(self, auth):
        self._auth = auth
 
    def mostrar(self):
   
        while True:
            print("\n=== Respawn Support: inicio de sesión ===")
            print("1. Iniciar sesión")
            print("0. Salir")
            opcion = input("Seleccione una opción: ").strip()
 
            if opcion == "0":
                return None
            if opcion == "1":
                usuario = self._pedir_credenciales()
                if usuario is not None:
                    return usuario
            else:
                print("Opción no válida.")
 
    def _pedir_credenciales(self):

        nombre = input("Nombre de usuario: ").strip()
        clave = getpass.getpass("Clave: ")  # no se muestra en pantalla
        try:
            usuario = self._auth.iniciar_sesion(nombre, clave)
        except (ErrorValidacion, ErrorPermiso, ErrorNoEncontrado) as error:
            print(f"Error: {error}")
            return None
        print(f"Bienvenido, {usuario.nombre_usuario} ({usuario.perfil}).")
        return usuario
 