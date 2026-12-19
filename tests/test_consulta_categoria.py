import io
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch

from datos.base_datos import BaseDatos
from datos.inicializar import inicializar
from datos.usuario_repo import UsuarioRepo
from datos.categoria_repo import CategoriaRepo
from datos.solicitud_repo import SolicitudRepo
from dominio.categoria import Categoria
from dominio.flujo_estados import FlujoEstados
from servicios.auth import ServicioAuth
from servicios.permisos import Permisos
from servicios.categorias import ServicioCategorias
from servicios.solicitudes import ServicioSolicitudes
from presentacion.menu_solicitudes import MenuSolicitudes
from utils.excepciones import ErrorValidacion, ErrorPermiso


class TestConsultaPorCategoria(unittest.TestCase):

    def setUp(self):
        self.bd = BaseDatos(":memory:")
        self.usuario_repo = UsuarioRepo(self.bd)
        self.categoria_repo = CategoriaRepo(self.bd)
        self.solicitud_repo = SolicitudRepo(self.bd)
        self.auth = ServicioAuth(self.usuario_repo)
        permisos = Permisos()
        self.servicio_categorias = ServicioCategorias(self.categoria_repo, permisos)
        self.servicio = ServicioSolicitudes(
            self.solicitud_repo, FlujoEstados(), self.servicio_categorias, permisos, self.bd
        )
        inicializar(self.bd, self.auth)
        self.admin = self.usuario_repo.buscar_por_nombre("admin")
        self.operador = self.usuario_repo.buscar_por_nombre("operador")
        self.cat_con_datos = self.categoria_repo.guardar(Categoria(None, "Con datos", "", True))
        self.cat_otra = self.categoria_repo.guardar(Categoria(None, "Otra", "", True))
        self.cat_vacia = self.categoria_repo.guardar(Categoria(None, "Vacía", "", True))
        self.cat_inactiva = self.categoria_repo.guardar(Categoria(None, "Inactiva", "", True))
        self.id_a = self._registrar("Ana", self.cat_con_datos)
        self.id_b = self._registrar("Beto", self.cat_con_datos)
        self.id_c = self._registrar("Carla", self.cat_otra)
        self.categoria_repo.desactivar(self.cat_inactiva)

    def tearDown(self):
        self.bd.cerrar()

    def _registrar(self, solicitante, categoria_id):
        return self.servicio.registrar(
            {
                "solicitante": solicitante,
                "descripcion": "Problema de " + solicitante,
                "categoria_id": categoria_id,
                "prioridad": "Media",
            },
            self.operador,
        )

    # Caso 1: consulta exitosa
    def test_consulta_exitosa_devuelve_solo_la_categoria_elegida(self):
        resultado = self.servicio.listar_por_categoria(self.cat_con_datos, self.operador)
        self.assertEqual([s.id for s in resultado], [self.id_a, self.id_b])
        self.assertTrue(all(s.categoria_id == self.cat_con_datos for s in resultado))

    def test_consulta_acepta_id_como_texto(self):
        resultado = self.servicio.listar_por_categoria(str(self.cat_otra), self.admin)
        self.assertEqual([s.id for s in resultado], [self.id_c])

    def test_consulta_incluye_canceladas(self):
        self.servicio.cancelar(self.id_a, self.admin)
        resultado = self.servicio.listar_por_categoria(self.cat_con_datos, self.admin)
        self.assertEqual([s.id for s in resultado], [self.id_a, self.id_b])
        self.assertTrue(resultado[0].cancelada)

    def test_sin_resultados_devuelve_lista_vacia(self):
        self.assertEqual(self.servicio.listar_por_categoria(self.cat_vacia, self.operador), [])

    def test_entrada_invalida_lanza_error_de_validacion(self):
        invalidos = ["abc", "", "   ", "-1", 0, -5, 1.5, None, True,
                     "1 OR 1=1", "1; DROP TABLE solicitudes;--", [1], 9999]
        for valor in invalidos:
            with self.subTest(valor=valor):
                with self.assertRaises(ErrorValidacion):
                    self.servicio.listar_por_categoria(valor, self.operador)

    def test_categoria_inactiva_se_rechaza(self):
        with self.assertRaises(ErrorValidacion):
            self.servicio.listar_por_categoria(self.cat_inactiva, self.operador)

    def test_intento_de_inyeccion_no_altera_la_base(self):
        total = len(self.servicio.listar())
        with self.assertRaises(ErrorValidacion):
            self.servicio.listar_por_categoria("1 OR 1=1", self.operador)
        self.assertEqual(self.solicitud_repo.listar_por_categoria("1 OR 1=1"), [])
        self.assertEqual(self.solicitud_repo.listar_por_categoria("1; DROP TABLE solicitudes"), [])
        self.assertEqual(len(self.servicio.listar()), total)

    def test_ambos_perfiles_pueden_consultar(self):
        for usuario in (self.admin, self.operador):
            with self.subTest(perfil=usuario.perfil):
                resultado = self.servicio.listar_por_categoria(self.cat_con_datos, usuario)
                self.assertEqual(len(resultado), 2)

    def test_sin_sesion_lanza_error_de_permiso(self):
        with self.assertRaises(ErrorPermiso):
            self.servicio.listar_por_categoria(self.cat_con_datos, None)

    def test_listar_general_sigue_funcionando(self):
        ids = [s.id for s in self.servicio.listar()]
        for esperado in (self.id_a, self.id_b, self.id_c):
            self.assertIn(esperado, ids)


class TestMenuConsultaPorCategoria(unittest.TestCase):

    def setUp(self):
        self.bd = BaseDatos(":memory:")
        usuario_repo = UsuarioRepo(self.bd)
        self.categoria_repo = CategoriaRepo(self.bd)
        auth = ServicioAuth(usuario_repo)
        permisos = Permisos()
        servicio_categorias = ServicioCategorias(self.categoria_repo, permisos)
        servicio = ServicioSolicitudes(
            SolicitudRepo(self.bd), FlujoEstados(), servicio_categorias, permisos, self.bd
        )
        inicializar(self.bd, auth)
        self.operador = usuario_repo.buscar_por_nombre("operador")
        self.categoria_repo.guardar(Categoria(None, "Streaming", "Sin solicitudes", True))
        self.menu = MenuSolicitudes(servicio, servicio_categorias)
        self.categorias = servicio_categorias.listar_activas()

    def tearDown(self):
        self.bd.cerrar()

    def _numero(self, nombre):
        for numero, categoria in enumerate(self.categorias, start=1):
            if categoria.nombre == nombre:
                return str(numero)

    def _ejecutar(self, respuesta):
        salida = io.StringIO()
        with patch("builtins.input", return_value=respuesta), redirect_stdout(salida):
            self.menu._listar_por_categoria(self.operador)
        return salida.getvalue()

    def test_menu_muestra_solicitudes_de_la_categoria(self):
        texto = self._ejecutar(self._numero("Red"))
        self.assertIn("Solicitudes de la categoría 'Red' (2)", texto)
        self.assertIn("Conexión fallida", texto)
        self.assertNotIn("Teclado sin respuesta", texto)

    def test_menu_muestra_mensaje_si_no_hay_resultados(self):
        texto = self._ejecutar(self._numero("Streaming"))
        self.assertIn("No hay solicitudes registradas en la categoría 'Streaming'.", texto)

    def test_menu_rechaza_entrada_invalida(self):
        for respuesta in ("abc", "0", "-1", "99", "", "1 OR 1=1"):
            with self.subTest(respuesta=respuesta):
                with self.assertRaises(ErrorValidacion):
                    self._ejecutar(respuesta)


if __name__ == "__main__":
    unittest.main()