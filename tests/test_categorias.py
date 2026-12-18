import unittest
from unittest.mock import Mock
from datos.base_datos import BaseDatos
from datos.categoria_repo import CategoriaRepo
from datos.inicializar import inicializar
from datos.solicitud_repo import SolicitudRepo
from datos.usuario_repo import UsuarioRepo
from dominio.categoria import Categoria
from dominio.solicitud import Historial, Solicitud

class TestCategoriaRepo(unittest.TestCase):
    def setUp(self):
        self.bd = BaseDatos(":memory:")
        self.addCleanup(self.bd.cerrar)
        auth = Mock(spec=["proteger_clave"])
        auth.proteger_clave.return_value = b"solo-prueba"
        inicializar(self.bd, auth)
        self.repo = CategoriaRepo(self.bd)

    def test_desactivar_con_solicitud(self):
        nueva = Categoria(None, "Monitor de prueba", "", True)
        cid = self.repo.guardar(nueva)
        self.assertIsInstance(cid, int)
        solicitudes = SolicitudRepo(self.bd)
        actor = UsuarioRepo(self.bd).buscar_por_nombre("operador")
        fecha = "2026-12-14 22:22:22"
        solicitud = Solicitud(
        None, "Demo", "Sin imagen", cid, fecha,
        "Media", "Pendiente", None, False,
        )
        with self.bd.transaccion():
            sid = solicitudes.guardar(solicitud)
            registro = Historial(None, sid, actor.id, "Creada", fecha)
            solicitudes.guardar_historial(registro)
        self.repo.desactivar(cid)
        guardada = next(c for c in self.repo.listar() if c.id == cid)
        self.assertIs(guardada.activa, False)
        self.assertEqual(solicitudes.buscar_por_id(sid).categoria_id, cid)
        self.assertEqual(solicitudes.listar_historial(sid)[0].accion, "Creada")