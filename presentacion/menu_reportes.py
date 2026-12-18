from utils.excepciones import ErrorValidacion, ErrorPermiso, ErrorNoEncontrado


class MenuReportes:

    def __init__(self, servicio_reportes):
        self._servicio_reportes = servicio_reportes

    def mostrar(self, usuario):
        while True:
            print("\n=== REPORTES ===")
            print("1. Solicitudes pendientes")
            print("2. Resumen por estado")
            print("0. Volver")
            opcion = input("Elige una opción: ").strip()
            try:
                if opcion == "1":
                    self._mostrar_pendientes()
                elif opcion == "2":
                    self._mostrar_resumen()
                elif opcion == "0":
                    return
                else:
                    print("Opción no válida.")
            except (ErrorValidacion, ErrorPermiso, ErrorNoEncontrado) as error:
                print(f"Error: {error}")

    def _mostrar_pendientes(self):
        pendientes = self._servicio_reportes.pendientes()
        if not pendientes:
            print("No hay solicitudes pendientes.")
            return
        print(f"\nSolicitudes pendientes: {len(pendientes)}")
        for solicitud in pendientes:
            print(
                f"#{solicitud.id} | {solicitud.fecha} | {solicitud.prioridad} | "
                f"{solicitud.solicitante}: {solicitud.descripcion}"
            )

    def _mostrar_resumen(self):
        resumen = self._servicio_reportes.resumen_por_estado()
        total = sum(resumen.values())
        if total == 0:
            print("No hay solicitudes registradas.")
            return
        print("\nResumen por estado (sin canceladas):")
        for estado, cantidad in resumen.items():
            print(f"{estado}: {cantidad}")
        print(f"Total: {total}")