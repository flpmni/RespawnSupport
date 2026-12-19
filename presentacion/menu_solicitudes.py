from dominio.flujo_estados import ESTADOS
from dominio.solicitud import PRIORIDADES
from utils.excepciones import ErrorValidacion, ErrorPermiso, ErrorNoEncontrado
from utils.validadores import entero_positivo


class _IntentosAgotados(ErrorValidacion):
    """Se agotaron los intentos del selector. El control vuelve al menú anterior."""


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
            print("8. Consultar solicitudes por prioridad")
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
                    self._listar_por_prioridad(usuario)
                elif opcion == "0":
                    return
                else:
                    print("Opción no válida.")
            except _IntentosAgotados as error:
                print(f"Error: {error}")
                return
            except (ErrorValidacion, ErrorPermiso, ErrorNoEncontrado) as error:
                print(f"Error: {error}")

    def _elegir(self, titulo, opciones, textos, permitir_mantener=False):
        if not opciones:
            raise ErrorValidacion(f"No hay opciones disponibles para: {titulo}.")
        print(f"\n{titulo}:")
        por_numero = {}
        for numero, texto in enumerate(textos, start=1):
            print(f"{numero}. {texto}")
            por_numero[str(numero)] = opciones[numero - 1]
        print("0. Mantener el valor actual" if permitir_mantener else "0. Volver")

        for intento in range(1, 4):
            respuesta = input("Elige una opción: ").strip()
            if respuesta == "0":
                return None
            if respuesta in por_numero:
                return por_numero[respuesta]
            if intento < 3:
                print(f"Error: opción inválida. Ingresa un número del 0 al {len(opciones)}.")
        raise _IntentosAgotados(
            "Opción inválida. Se agotaron los 3 intentos. Volviendo al menú principal."
        )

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
        if categoria is None:
            return
        prioridad = self._elegir("Prioridad", PRIORIDADES, PRIORIDADES)
        if prioridad is None:
            return
        datos = {
            "solicitante": solicitante,
            "descripcion": descripcion,
            "categoria_id": categoria.id,
            "prioridad": prioridad,
        }
        nuevo_id = self._servicio_solicitudes.registrar(datos, usuario)
        print(f"Solicitud #{nuevo_id} registrada.")

    def _listar(self):
        solicitudes = self._servicio_solicitudes.listar()
        self._mostrar_solicitudes(solicitudes, "No hay solicitudes registradas.")

    def _listar_por_prioridad(self, usuario):
        prioridad = self._elegir("Filtrar por prioridad", PRIORIDADES, PRIORIDADES)
        if prioridad is None:
            return
        solicitudes = self._servicio_solicitudes.listar_por_prioridad(prioridad, usuario)
        if solicitudes:
            print(f"\nSolicitudes con prioridad {prioridad}: {len(solicitudes)}")
        self._mostrar_solicitudes(solicitudes, f"No hay solicitudes con prioridad {prioridad}.")

    def _mostrar_solicitudes(self, solicitudes, mensaje_vacio):
        if not solicitudes:
            print(mensaje_vacio)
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
        if nuevo is None:
            return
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