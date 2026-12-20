from dominio.flujo_estados import ESTADOS
from dominio.solicitud import PRIORIDADES
from utils.excepciones import ErrorValidacion, ErrorPermiso, ErrorNoEncontrado
from utils.validadores import entero_positivo


class MenuSolicitudes:

    def __init__(self, servicio_solicitudes, servicio_categorias):
        self._servicio_solicitudes = servicio_solicitudes
        self._servicio_categorias = servicio_categorias

    def mostrar(self, usuario):
        while True:
            print("\n=== SOLICITUDES ===")
            print("1. Registrar solicitud")
            print("2. Listar solicitudes")
            print("3. Buscar solicitud por id")
            print("4. Modificar solicitud")
            print("5. Tomar solicitud como responsable")
            print("6. Cambiar estado")
            print("7. Cancelar solicitud")
            print("8. Consultar solicitudes por categoría")
            print("0. Volver")
            opcion = input("Elige una opción: ").strip()
            try:
                if opcion == "1":
                    self._registrar(usuario)
                elif opcion == "2":
                    self._listar()
                elif opcion == "3":
                    self._buscar()
                elif opcion == "4":
                    self._modificar(usuario)
                elif opcion == "5":
                    self._tomar_responsable(usuario)
                elif opcion == "6":
                    self._cambiar_estado(usuario)
                elif opcion == "7":
                    self._cancelar(usuario)
                elif opcion == "8":
                    self._listar_por_categoria(usuario)   
                elif opcion == "0":
                    return
                else:
                    print("Opción no válida.")
            except (ErrorValidacion, ErrorPermiso, ErrorNoEncontrado) as error:
                print(f"Error: {error}")

    def _elegir(self, titulo, opciones, textos, permitir_mantener=False):
        if not opciones:
            raise ErrorValidacion(f"No hay opciones disponibles para: {titulo}.")
        print(f"\n{titulo}:")
        for numero, texto in enumerate(textos, start=1):
            print(f"{numero}. {texto}")
        if permitir_mantener:
            print("0. Mantener el valor actual")
        respuesta = input("Elige una opción: ").strip()
        if permitir_mantener and respuesta == "0":
            return None
        indice = entero_positivo(respuesta) - 1
        if indice >= len(opciones):
            raise ErrorValidacion("Opción no válida.")
        return opciones[indice]

    def _pedir_id(self):
        return entero_positivo(input("Id de la solicitud: ").strip())

    def _nombres_categorias(self):
        return {categoria.id: categoria.nombre for categoria in self._servicio_categorias.listar_activas()}

    def _formatear(self, solicitud, nombres_categorias):
        categoria = nombres_categorias.get(solicitud.categoria_id, f"{solicitud.categoria_id} (inactiva)")
        if solicitud.responsable_id is None:
            responsable = "Sin asignar"
        else:
            responsable = f"Usuario #{solicitud.responsable_id}"
        marca = " [CANCELADA]" if solicitud.cancelada else ""
        return (
            f"#{solicitud.id} | {solicitud.fecha} | {solicitud.estado} | {solicitud.prioridad} | "
            f"{categoria} | {solicitud.solicitante}: {solicitud.descripcion} | "
            f"Responsable: {responsable}{marca}"
        )

    def _registrar(self, usuario):
        solicitante = input("Nombre del solicitante: ")
        descripcion = input("Descripción del problema: ")
        categorias = self._servicio_categorias.listar_activas()
        categoria = self._elegir("Categoría", categorias, [c.nombre for c in categorias])
        prioridad = self._elegir("Prioridad", PRIORIDADES, PRIORIDADES)
        datos = {
            "solicitante": solicitante,
            "descripcion": descripcion,
            "categoria_id": categoria.id,
            "prioridad": prioridad,
        }
        nuevo_id = self._servicio_solicitudes.registrar(datos, usuario)
        print(f"Solicitud #{nuevo_id} registrada.")

    def _listar_por_categoria(self, usuario):
        categorias = self._servicio_categorias.listar_activas()
        categoria = self._elegir("Categoría a consultar", categorias, [c.nombre for c in categorias])
        solicitudes = self._servicio_solicitudes.listar_por_categoria(categoria.id, usuario)
        if not solicitudes:
            print(f"No hay solicitudes registradas en la categoría '{categoria.nombre}'.")
            return
        print(f"\nSolicitudes de la categoría '{categoria.nombre}' ({len(solicitudes)}):")
        nombres = self._nombres_categorias()
        for solicitud in solicitudes:
            print(self._formatear(solicitud, nombres))

    def _listar(self):
        solicitudes = self._servicio_solicitudes.listar()
        if not solicitudes:
            print("No hay solicitudes registradas.")
            return
        nombres = self._nombres_categorias()
        for solicitud in solicitudes:
            print(self._formatear(solicitud, nombres))

    def _buscar(self):
        id = self._pedir_id()
        solicitud = self._servicio_solicitudes.buscar_por_id(id)
        print(self._formatear(solicitud, self._nombres_categorias()))
        print("Historial:")
        for registro in self._servicio_solicitudes.listar_historial(id):
            print(f"  {registro.fecha_hora} | Usuario #{registro.usuario_id} | {registro.accion}")

    def _modificar(self, usuario):
        id = self._pedir_id()
        solicitud = self._servicio_solicitudes.buscar_por_id(id)
        print(self._formatear(solicitud, self._nombres_categorias()))
        print("Deja el campo vacío para mantener el valor actual.")
        solicitante = input(f"Solicitante [{solicitud.solicitante}]: ").strip()
        if solicitante:
            solicitud.solicitante = solicitante
        descripcion = input(f"Descripción [{solicitud.descripcion}]: ").strip()
        if descripcion:
            solicitud.descripcion = descripcion
        categorias = self._servicio_categorias.listar_activas()
        categoria = self._elegir("Categoría", categorias, [c.nombre for c in categorias], True)
        if categoria is not None:
            solicitud.categoria_id = categoria.id
        prioridad = self._elegir("Prioridad", PRIORIDADES, PRIORIDADES, True)
        if prioridad is not None:
            solicitud.prioridad = prioridad
        self._servicio_solicitudes.modificar(solicitud, usuario)
        print("Solicitud modificada.")

    def _tomar_responsable(self, usuario):
        id = self._pedir_id()
        self._servicio_solicitudes.asignar_responsable(id, usuario)
        print(f"Ahora eres responsable de la solicitud #{id}.")

    def _cambiar_estado(self, usuario):
        id = self._pedir_id()
        solicitud = self._servicio_solicitudes.buscar_por_id(id)
        print(f"Estado actual: {solicitud.estado}")
        estados = [estado for estado in ESTADOS if estado != solicitud.estado]
        nuevo = self._elegir("Nuevo estado", estados, estados)
        self._servicio_solicitudes.cambiar_estado(id, nuevo, usuario)
        print(f"La solicitud #{id} pasó a {nuevo}.")

    def _cancelar(self, usuario):
        id = self._pedir_id()
        confirmacion = input(f"¿Seguro que quieres cancelar la solicitud #{id}? (s/n): ").strip().lower()
        if confirmacion != "s":
            print("Operación anulada.")
            return
        self._servicio_solicitudes.cancelar(id, usuario)
        print(f"Solicitud #{id} cancelada.")