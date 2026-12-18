import unittest

from datos.base_datos import BaseDatos
from datos.categoria_repo import CategoriaRepo
from datos.inicializar import inicializar
from datos.solicitud_repo import SolicitudRepo
from datos.usuario_repo import UsuarioRepo
from dominio.categoria import Categoria
from dominio.flujo_estados import FlujoEstados
from dominio.solicitud import Historial, Solicitud
from servicios.auth import ServicioAuth
from servicios.categorias import ServicioCategorias
from servicios.permisos import Permisos
from servicios.solicitudes import ServicioSolicitudes
from utils.excepciones import ErrorNoEncontrado, ErrorPermiso, ErrorValidacion
from utils.validadores import entero_positivo, texto_obligatorio


class TestValidadores(unittest.TestCase):
    def test_texto_limpio(self):
        self.assertEqual(texto_obligatorio("  PC gamer  "), "PC gamer")

    def test_texto_invalido(self):
        for dato in ("", "   ", "\t\n", None, 12):
            with self.subTest(dato=dato):
                with self.assertRaises(ErrorValidacion):
                    texto_obligatorio(dato)

    def test_id_positivo(self):
        for dato in (" 7 ", 7):
            with self.subTest(dato=dato):
                numero = entero_positivo(dato)
                self.assertIs(type(numero), int)
                self.assertEqual(numero, 7)

    def test_id_invalido(self):
        for dato in ("abc", "0", "", "2.4", 0, -1, "-3", 1.5, True, False, None):
            with self.subTest(dato=dato):
                with self.assertRaises(ErrorValidacion):
                    entero_positivo(dato)


class _CasoConDatos(unittest.TestCase):
    def setUp(self):
        self.bd = BaseDatos(":memory:")
        self.addCleanup(self.bd.cerrar)
        usuarios = UsuarioRepo(self.bd)
        inicializar(self.bd, ServicioAuth(usuarios))
        self.admin = usuarios.buscar_por_nombre("admin")
        self.operador = usuarios.buscar_por_nombre("operador")
        self.repo = CategoriaRepo(self.bd)


class TestCategoriaRepo(_CasoConDatos):
    def test_desactivar_con_solicitud(self):
        nueva = Categoria(None, "Monitor de prueba", "", True)
        cid = self.repo.guardar(nueva)
        self.assertIsInstance(cid, int)
        solicitudes = SolicitudRepo(self.bd)
        actor = self.operador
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


class TestServicioCategorias(_CasoConDatos):
    def setUp(self):
        super().setUp()
        self.permisos = Permisos()
        self.servicio = ServicioCategorias(self.repo, self.permisos)

    def _leer(self, id):
        return next(c for c in self.repo.listar() if c.id == id)

    def test_registro(self):
        id = self.servicio.registrar("  Monitores  ", "", self.admin)
        self.assertIs(type(id), int)
        creada = self._leer(id)
        self.assertEqual((creada.nombre, creada.descripcion), ("Monitores", ""))
        self.assertIs(creada.activa, True)
        self.assertIn(id, [c.id for c in self.servicio.listar_activas()])

    def test_nombre_en_blanco(self):
        antes = len(self.repo.listar())
        with self.assertRaises(ErrorValidacion):
            self.servicio.registrar("   ", "Ejemplo", self.admin)
        self.assertEqual(len(self.repo.listar()), antes)

    def test_duplicado_activo_o_inactivo(self):
        id = self.servicio.registrar("Monitores", "", self.admin)
        with self.assertRaises(ErrorValidacion):
            self.servicio.registrar(" Monitores ", "", self.admin)
        self.servicio.desactivar(id, self.admin)
        with self.assertRaises(ErrorValidacion):
            self.servicio.registrar("Monitores", "otra", self.admin)
        self.assertEqual(sum(c.nombre == "Monitores" for c in self.repo.listar()), 1)

    def test_desactivar_conserva_fila(self):
        id = self.servicio.registrar("Monitores", "", self.admin)
        self.servicio.desactivar(str(id), self.admin)
        self.assertIs(self._leer(id).activa, False)
        self.assertNotIn(id, [c.id for c in self.servicio.listar_activas()])

    def test_editar_mismo_nombre_y_conservar_estado(self):
        id = self.servicio.registrar("Monitores", "", self.admin)
        self.servicio.modificar(Categoria(id, "Monitores", " LCD ", False), self.admin)
        guardada = self._leer(id)
        self.assertEqual(guardada.descripcion, "LCD")
        self.assertIs(guardada.activa, True)
        self.servicio.desactivar(id, self.admin)
        self.servicio.modificar(Categoria(id, "Pantallas", "", True), self.admin)
        self.assertIs(self._leer(id).activa, False)
        self.assertEqual(self._leer(id).nombre, "Pantallas")

    def test_editar_con_nombre_ajeno(self):
        self.servicio.registrar("Monitores", "", self.admin)
        segundo = self.servicio.registrar("Pantallas", "", self.admin)
        with self.assertRaises(ErrorValidacion):
            self.servicio.modificar(Categoria(segundo, "Monitores", "", True), self.admin)
        self.assertEqual(self._leer(segundo).nombre, "Pantallas")

    def test_id_invalido_o_inexistente(self):
        with self.assertRaises(ErrorValidacion):
            self.servicio.desactivar("abc", self.admin)
        inexistente = max((c.id for c in self.repo.listar()), default=0) + 1
        with self.assertRaises(ErrorNoEncontrado):
            self.servicio.desactivar(inexistente, self.admin)
        with self.assertRaises(ErrorNoEncontrado):
            self.servicio.modificar(Categoria(inexistente, "Demo", "", True), self.admin)

    def test_operador_sin_permiso_de_escritura(self):
        id = self.servicio.registrar("Monitores", "", self.admin)
        antes = len(self.repo.listar())
        with self.assertRaises(ErrorPermiso):
            self.servicio.registrar("Otra", "", self.operador)
        with self.assertRaises(ErrorPermiso):
            self.servicio.modificar(Categoria(id, "Otra", "", True), self.operador)
        with self.assertRaises(ErrorPermiso):
            self.servicio.desactivar(id, self.operador)
        self.assertEqual(len(self.repo.listar()), antes)
        self.assertEqual(self._leer(id).nombre, "Monitores")
        self.assertIs(self._leer(id).activa, True)

    def test_integracion_con_solicitudes(self):
        solicitudes = ServicioSolicitudes(
            SolicitudRepo(self.bd), FlujoEstados(), self.servicio, self.permisos, self.bd
        )
        id = self.servicio.registrar("Monitores", "", self.admin)
        datos = {
            "solicitante": "Demo Sprint 2",
            "descripcion": "  Sin señal  ",
            "categoria_id": str(id),
            "prioridad": "Media",
        }
        sid = solicitudes.registrar(datos, self.operador)
        self.servicio.desactivar(id, self.admin)
        previa = solicitudes.buscar_por_id(sid)
        self.assertEqual(previa.categoria_id, id)
        self.assertEqual(previa.descripcion, "Sin señal")
        self.assertEqual(solicitudes.listar_historial(sid)[0].accion, "Creada")
        with self.assertRaises(ErrorValidacion):
            solicitudes.registrar(datos, self.operador)
        otra_id = self.servicio.registrar("Accesorios de prueba", "", self.admin)
        otro_sid = solicitudes.registrar(dict(datos, categoria_id=otra_id), self.operador)
        otra = solicitudes.buscar_por_id(otro_sid)
        otra.categoria_id = id
        with self.assertRaises(ErrorValidacion):
            solicitudes.modificar(otra, self.operador)
        self.assertEqual(solicitudes.buscar_por_id(otro_sid).categoria_id, otra_id)
