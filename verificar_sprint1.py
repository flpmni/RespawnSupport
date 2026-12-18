"""Comprobación local del Sprint 1 de RespawnSupport.

Guarda este archivo junto a main.py y ejecuta python verificar_sprint1.py.
Solo usa SQLite en memoria y la biblioteca estándar. No toca respawn.db.
"""

import unittest
from datetime import datetime
from unittest.mock import Mock

from datos.base_datos import BaseDatos
from datos.categoria_repo import CategoriaRepo
from datos.inicializar import inicializar
from datos.solicitud_repo import SolicitudRepo
from datos.usuario_repo import UsuarioRepo
from dominio.flujo_estados import FlujoEstados
from dominio.solicitud import PRIORIDADES


class TestCargaSprint1(unittest.TestCase):
    def setUp(self):
        self.bd = BaseDatos(":memory:")
        self.addCleanup(self.bd.cerrar)
        # Sustituto de prueba permitido por el plan hasta integrar ServicioAuth.
        self.auth = Mock(spec=["proteger_clave"])
        self.auth.proteger_clave.return_value = b"solo-para-esta-prueba"
        inicializar(self.bd, self.auth)
        self.categorias = CategoriaRepo(self.bd)
        self.usuarios = UsuarioRepo(self.bd)
        self.solicitudes = SolicitudRepo(self.bd)

    def _filas(self):
        # Se comparan los valores y los ids para detectar también reemplazos.
        with self.bd.transaccion() as cursor:
            estado = {}
            for tabla, consulta in (
                ("usuarios", "SELECT * FROM usuarios ORDER BY id"),
                ("categorias", "SELECT * FROM categorias ORDER BY id"),
                ("solicitudes", "SELECT * FROM solicitudes ORDER BY id"),
                ("historial", "SELECT * FROM historial ORDER BY id"),
            ):
                estado[tabla] = [tuple(f) for f in cursor.execute(consulta)]
            return estado

    def test_repetir_inicializacion_conserva_las_filas(self):
        antes = self._filas()
        inicializar(self.bd, self.auth)
        self.assertEqual(antes, self._filas(), "Cambian las filas al reiniciar")
        print("\nPrimera y segunda carga con los mismos registros")
        for tabla, filas in antes.items():
            print(f"  {tabla} = {len(filas)}")

    def test_usuarios_y_categorias_iniciales(self):
        usuarios = {u.nombre_usuario: u.perfil for u in self.usuarios.listar()}
        self.assertEqual(usuarios, {"admin": "Administrador", "operador": "Operador"})
        categorias = self.categorias.listar()
        self.assertEqual(
            {c.nombre for c in categorias},
            {"PC gamer", "Periféricos", "Red", "Cuentas"},
        )
        self.assertTrue(all(c.activa for c in categorias))

    def test_cinco_solicitudes_y_sus_referencias(self):
        solicitudes = self.solicitudes.listar()
        self.assertEqual(len(solicitudes), 5)
        self.assertEqual(len({s.descripcion for s in solicitudes}), 5)
        vigentes = [s for s in solicitudes if not s.cancelada]
        self.assertCountEqual(
            [s.estado for s in vigentes],
            ["Pendiente", "En proceso", "Resuelta", "Cerrada"],
        )
        self.assertEqual(sum(s.cancelada for s in solicitudes), 1)
        for s in solicitudes:
            self.assertIn(s.prioridad, PRIORIDADES)
            if s.estado == "Pendiente" and not s.cancelada:
                self.assertIsNone(s.responsable_id)
            if s.estado != "Pendiente":
                self.assertIsNotNone(s.responsable_id)
        with self.bd.transaccion() as cursor:
            self.assertEqual(cursor.execute("PRAGMA foreign_key_check").fetchall(), [])

    def test_historial_reproduce_el_estado_de_cada_solicitud(self):
        # La cantidad de acciones depende del recorrido elegido para cada caso.
        flujo = FlujoEstados()
        usuarios = {u.id: u for u in self.usuarios.listar()}
        solicitudes = self.solicitudes.listar()
        self.assertTrue(solicitudes, "Faltan solicitudes")
        for s in solicitudes:
            with self.subTest(solicitud=s.solicitante):
                historial = self.solicitudes.listar_historial(s.id)
                self.assertTrue(historial, "Falta el historial")
                self.assertEqual(historial[0].accion, "Creada")
                self.assertEqual(historial[0].fecha_hora, s.fecha)
                estado, responsable, cancelada = "Pendiente", None, False
                anterior = None
                for indice, registro in enumerate(historial):
                    fecha = datetime.strptime(registro.fecha_hora, "%Y-%m-%d %H:%M:%S")
                    if anterior is not None:
                        self.assertGreaterEqual(fecha, anterior)
                    anterior = fecha
                    self.assertIn(registro.usuario_id, usuarios)
                    self.assertFalse(cancelada)
                    self.assertNotEqual(estado, "Cerrada")
                    accion = registro.accion
                    if indice == 0:
                        continue
                    if accion == "Responsable asignado":
                        responsable = registro.usuario_id
                    elif accion.startswith("Estado: "):
                        origen, destino = accion[8:].split(" -> ")
                        self.assertEqual(origen, estado)
                        self.assertTrue(flujo.puede_cambiar(origen, destino))
                        if destino == "En proceso":
                            self.assertIsNotNone(responsable)
                        estado = destino
                    elif accion == "Cancelada":
                        self.assertEqual(usuarios[registro.usuario_id].perfil, "Administrador")
                        cancelada = True
                    elif accion != "Modificada":
                        self.fail(f"Acción desconocida {accion}")
                self.assertEqual((estado, responsable, cancelada),
                                 (s.estado, s.responsable_id, s.cancelada))


if __name__ == "__main__":
    unittest.main(verbosity=2)
