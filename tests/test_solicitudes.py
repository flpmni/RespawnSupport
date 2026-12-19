import os
import shutil
import sqlite3
import tempfile
import unittest

from datos.base_datos import BaseDatos
from datos.inicializar import inicializar
from datos.usuario_repo import UsuarioRepo
from datos.categoria_repo import CategoriaRepo
from datos.solicitud_repo import SolicitudRepo
from dominio.categoria import Categoria
from dominio.flujo_estados import FlujoEstados
from dominio.usuario import Usuario
from servicios.auth import ServicioAuth
from servicios.permisos import Permisos
from servicios.categorias import ServicioCategorias
from servicios.solicitudes import ServicioSolicitudes
from servicios.reportes import ServicioReportes
from utils.excepciones import ErrorValidacion, ErrorPermiso, ErrorNoEncontrado


class TestSolicitudes(unittest.TestCase):

    def setUp(self):
        self.bd = BaseDatos(":memory:")
        self._armar_servicios(self.bd)
        inicializar(self.bd, self.auth)
        self.admin = self.usuario_repo.buscar_por_nombre("admin")
        self.operador = self.usuario_repo.buscar_por_nombre("operador")
        self.categoria_id = self.categoria_repo.guardar(
            Categoria(None, "Categoría de prueba", "Solo para tests", True)
        )
        self.categoria_inactiva_id = self.categoria_repo.guardar(
            Categoria(None, "Categoría inactiva de prueba", "Solo para tests", True)
        )
        self.categoria_repo.desactivar(self.categoria_inactiva_id)

    def tearDown(self):
        self.bd.cerrar()

    def _armar_servicios(self, bd):
        self.usuario_repo = UsuarioRepo(bd)
        self.categoria_repo = CategoriaRepo(bd)
        self.solicitud_repo = SolicitudRepo(bd)
        self.auth = ServicioAuth(self.usuario_repo)
        permisos = Permisos()
        servicio_categorias = ServicioCategorias(self.categoria_repo, permisos)
        self.servicio = ServicioSolicitudes(
            self.solicitud_repo, FlujoEstados(), servicio_categorias, permisos, bd
        )
        self.reportes = ServicioReportes(self.solicitud_repo)

    def _datos(self, **cambios):
        datos = {
            "solicitante": "Ana",
            "descripcion": "El PC no enciende",
            "categoria_id": self.categoria_id,
            "prioridad": "Alta",
        }
        datos.update(cambios)
        return datos

    def _registrar(self, usuario=None):
        return self.servicio.registrar(self._datos(), usuario or self.operador)

    def _acciones(self, id):
        return [registro.accion for registro in self.servicio.listar_historial(id)]

    def test_registrar_crea_pendiente_con_historial(self):
        id = self._registrar()
        solicitud = self.servicio.buscar_por_id(id)
        self.assertEqual(solicitud.estado, "Pendiente")
        self.assertIsNone(solicitud.responsable_id)
        self.assertFalse(solicitud.cancelada)
        self.assertEqual(self._acciones(id), ["Creada"])

    def test_registrar_limpia_espacios(self):
        id = self.servicio.registrar(self._datos(solicitante="  Luis  "), self.operador)
        self.assertEqual(self.servicio.buscar_por_id(id).solicitante, "Luis")

    def test_registrar_texto_vacio_lanza_error(self):
        with self.assertRaises(ErrorValidacion):
            self.servicio.registrar(self._datos(descripcion="   "), self.operador)

    def test_registrar_prioridad_invalida_lanza_error(self):
        with self.assertRaises(ErrorValidacion):
            self.servicio.registrar(self._datos(prioridad="Urgente"), self.operador)

    def test_registrar_categoria_inactiva_lanza_error(self):
        with self.assertRaises(ErrorValidacion):
            self.servicio.registrar(
                self._datos(categoria_id=self.categoria_inactiva_id), self.operador
            )

    def test_buscar_id_inexistente_lanza_no_encontrado(self):
        with self.assertRaises(ErrorNoEncontrado):
            self.servicio.buscar_por_id(9999)

    def test_en_proceso_sin_responsable_lanza_error(self):
        id = self._registrar()
        with self.assertRaises(ErrorValidacion):
            self.servicio.cambiar_estado(id, "En proceso", self.operador)

    def test_transicion_no_permitida_lanza_error(self):
        id = self._registrar()
        with self.assertRaises(ErrorValidacion):
            self.servicio.cambiar_estado(id, "Resuelta", self.operador)

    def test_ciclo_completo_deja_historial(self):
        id = self._registrar()
        self.servicio.asignar_responsable(id, self.operador)
        self.servicio.cambiar_estado(id, "En proceso", self.operador)
        self.servicio.cambiar_estado(id, "Resuelta", self.operador)
        self.servicio.cambiar_estado(id, "En proceso", self.operador)
        self.servicio.cambiar_estado(id, "Resuelta", self.operador)
        self.servicio.cambiar_estado(id, "Cerrada", self.operador)
        solicitud = self.servicio.buscar_por_id(id)
        self.assertEqual(solicitud.estado, "Cerrada")
        self.assertEqual(solicitud.responsable_id, self.operador.id)
        self.assertEqual(
            self._acciones(id),
            [
                "Creada",
                "Responsable asignado",
                "Estado: Pendiente -> En proceso",
                "Estado: En proceso -> Resuelta",
                "Estado: Resuelta -> En proceso",
                "Estado: En proceso -> Resuelta",
                "Estado: Resuelta -> Cerrada",
            ],
        )

    def test_cerrada_no_cambia_estado(self):
        id = self._registrar()
        self.servicio.asignar_responsable(id, self.operador)
        for estado in ("En proceso", "Resuelta", "Cerrada"):
            self.servicio.cambiar_estado(id, estado, self.operador)
        with self.assertRaises(ErrorValidacion):
            self.servicio.cambiar_estado(id, "En proceso", self.operador)

    def test_operador_no_puede_cancelar(self):
        id = self._registrar()
        with self.assertRaises(ErrorPermiso):
            self.servicio.cancelar(id, self.operador)

    def test_cancelar_no_borra_ni_cambia_estado(self):
        id = self._registrar()
        self.servicio.cancelar(id, self.admin)
        solicitud = self.servicio.buscar_por_id(id)
        self.assertTrue(solicitud.cancelada)
        self.assertEqual(solicitud.estado, "Pendiente")
        self.assertIn(id, [s.id for s in self.servicio.listar()])
        self.assertEqual(self._acciones(id), ["Creada", "Cancelada"])

    def test_cancelada_queda_congelada(self):
        id = self._registrar()
        self.servicio.cancelar(id, self.admin)
        with self.assertRaises(ErrorValidacion):
            self.servicio.asignar_responsable(id, self.operador)

    def test_modificar_solo_cambia_campos_editables(self):
        id = self._registrar()
        self.servicio.asignar_responsable(id, self.operador)
        solicitud = self.servicio.buscar_por_id(id)
        solicitud.descripcion = "El PC enciende pero no da imagen"
        solicitud.prioridad = "Crítica"
        solicitud.estado = "Cerrada"
        self.servicio.modificar(solicitud, self.operador)
        guardada = self.servicio.buscar_por_id(id)
        self.assertEqual(guardada.descripcion, "El PC enciende pero no da imagen")
        self.assertEqual(guardada.prioridad, "Crítica")
        self.assertEqual(guardada.estado, "Pendiente")
        self.assertEqual(guardada.responsable_id, self.operador.id)

    def test_reportes_excluyen_canceladas(self):
        antes = self.reportes.resumen_por_estado()
        id_pendiente = self._registrar()
        id_cancelada = self._registrar()
        self.servicio.cancelar(id_cancelada, self.admin)
        despues = self.reportes.resumen_por_estado()
        self.assertEqual(despues["Pendiente"], antes["Pendiente"] + 1)
        self.assertEqual(set(despues), {"Pendiente", "En proceso", "Resuelta", "Cerrada"})
        ids_pendientes = [s.id for s in self.reportes.pendientes()]
        self.assertIn(id_pendiente, ids_pendientes)
        self.assertNotIn(id_cancelada, ids_pendientes)

    def test_falla_del_historial_revierte_la_solicitud(self):
        cantidad_antes = len(self.servicio.listar())
        fantasma = Usuario(9999, "fantasma", b"", "Administrador", True)
        with self.assertRaises(sqlite3.IntegrityError):
            self.servicio.registrar(self._datos(), fantasma)
        self.assertEqual(len(self.servicio.listar()), cantidad_antes)
        
    # Comienzo de pruebas del desafio personal
        
    def test_listar_por_estado_devuelve_solo_solicitudes_del_estado(self):
        id_pendiente = self._registrar()
        id_en_proceso = self._registrar()

        self.servicio.asignar_responsable(id_en_proceso, self.operador)
        self.servicio.cambiar_estado(id_en_proceso, "En proceso", self.operador)

        solicitudes = self.servicio.listar_por_estado("En proceso")

        ids_obtenidos = [solicitud.id for solicitud in solicitudes]

        self.assertIn(id_en_proceso, ids_obtenidos)
        self.assertNotIn(id_pendiente, ids_obtenidos)
        self.assertTrue(
            all(solicitud.estado == "En proceso" for solicitud in solicitudes)
        )

    def test_listar_por_estado_sin_resultados_devuelve_lista_vacia(self):
        with self.bd.transaccion() as cursor:
            cursor.execute("DELETE FROM historial")
            cursor.execute("DELETE FROM solicitudes")

        solicitudes = self.servicio.listar_por_estado("Pendiente")

        self.assertEqual(solicitudes, [])

    def test_listar_por_estado_invalido_lanza_error(self):
        with self.assertRaises(ErrorValidacion):
            self.servicio.listar_por_estado("En espera")
            
    # Fin de pruebas del desafio personal

class TestPersistencia(unittest.TestCase):

    def setUp(self):
        self.carpeta = tempfile.mkdtemp()
        self.ruta = os.path.join(self.carpeta, "prueba.db")

    def tearDown(self):
        shutil.rmtree(self.carpeta, ignore_errors=True)

    def _abrir(self):
        bd = BaseDatos(self.ruta)
        usuario_repo = UsuarioRepo(bd)
        categoria_repo = CategoriaRepo(bd)
        auth = ServicioAuth(usuario_repo)
        permisos = Permisos()
        servicio = ServicioSolicitudes(
            SolicitudRepo(bd),
            FlujoEstados(),
            ServicioCategorias(categoria_repo, permisos),
            permisos,
            bd,
        )
        inicializar(bd, auth)
        return bd, usuario_repo, categoria_repo, servicio

    def test_los_datos_sobreviven_al_cerrar_y_abrir(self):
        bd, usuario_repo, categoria_repo, servicio = self._abrir()
        categoria_id = categoria_repo.guardar(Categoria(None, "Persistencia", "", True))
        operador = usuario_repo.buscar_por_nombre("operador")
        id = servicio.registrar(
            {
                "solicitante": "Ana",
                "descripcion": "Prueba de persistencia",
                "categoria_id": categoria_id,
                "prioridad": "Media",
            },
            operador,
        )
        bd.cerrar()

        bd, usuario_repo, categoria_repo, servicio = self._abrir()
        solicitud = servicio.buscar_por_id(id)
        self.assertEqual(solicitud.descripcion, "Prueba de persistencia")
        self.assertEqual(
            [registro.accion for registro in servicio.listar_historial(id)], ["Creada"]
        )
        bd.cerrar()


if __name__ == "__main__":
    unittest.main()