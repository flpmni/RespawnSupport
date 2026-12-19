import io
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch

from datos.base_datos import BaseDatos
from datos.categoria_repo import CategoriaRepo
from datos.inicializar import inicializar
from datos.solicitud_repo import SolicitudRepo
from datos.usuario_repo import UsuarioRepo
from dominio.flujo_estados import FlujoEstados
from presentacion.menu_solicitudes import MenuSolicitudes
from servicios.auth import ServicioAuth
from servicios.categorias import ServicioCategorias
from servicios.permisos import Permisos
from servicios.solicitudes import ServicioSolicitudes
from utils.excepciones import ErrorPermiso, ErrorValidacion


class TestPrioridad(unittest.TestCase):

    def setUp(self):
        self.bd = BaseDatos(":memory:")
        self.addCleanup(self.bd.cerrar)
        usuarios = UsuarioRepo(self.bd)
        inicializar(self.bd, ServicioAuth(usuarios))
        self.admin = usuarios.buscar_por_nombre("admin")
        self.operador = usuarios.buscar_por_nombre("operador")
        permisos = Permisos()
        categorias = ServicioCategorias(CategoriaRepo(self.bd), permisos)
        self.repo = SolicitudRepo(self.bd)
        self.servicio = ServicioSolicitudes(
            self.repo, FlujoEstados(), categorias, permisos, self.bd
        )
        self.menu = MenuSolicitudes(self.servicio, categorias)

    def _ejecutar_menu(self, *entradas):
        salida = io.StringIO()
        with patch("builtins.input", side_effect=entradas) as leer, redirect_stdout(salida):
            self.menu.mostrar(self.operador)
        self.assertEqual(leer.call_count, len(entradas))
        return salida.getvalue()

    def test_alta_devuelve_solo_coincidencias_para_ambos_perfiles(self):
        for usuario in (self.admin, self.operador):
            with self.subTest(perfil=usuario.perfil):
                filas = self.servicio.listar_por_prioridad("Alta", usuario)
                self.assertEqual([s.solicitante for s in filas], ["Test 2", "Test 4"])
                self.assertTrue(all(s.prioridad == "Alta" for s in filas))
        salida = self._ejecutar_menu("8", "3", "0")
        self.assertIn("Solicitudes con prioridad Alta: 2", salida)
        self.assertIn("Teclado sin respuesta", salida)
        self.assertIn("Equipo sin imagen", salida)
        self.assertNotIn("Cuenta bloqueada", salida)

    def test_sin_resultados_para_media(self):
        # La carga inicial usa las cuatro prioridades. Solo se cambia la copia en memoria.
        solicitud = next(s for s in self.servicio.listar() if s.prioridad == "Media")
        solicitud.prioridad = "Alta"
        self.servicio.modificar(solicitud, self.operador)
        self.assertEqual(self.servicio.listar_por_prioridad("Media", self.operador), [])
        salida = self._ejecutar_menu("8", "2", "0")
        self.assertIn("No hay solicitudes con prioridad Media.", salida)
        self.assertNotIn("Responsable:", salida)

    def test_entrada_invalida_permite_corregir_al_tercer_intento(self):
        salida = self._ejecutar_menu("8", "texto", "9", "4", "0")
        self.assertEqual(salida.count("Error: opción inválida"), 2)
        self.assertIn("Solicitudes con prioridad Crítica: 1", salida)
        self.assertIn("Cuenta bloqueada", salida)

    def test_tres_errores_devuelven_al_menu_principal_sin_consultar(self):
        with patch.object(self.repo, "listar_por_prioridad") as consulta:
            salida = self._ejecutar_menu("8", "", "-1", "5")
            consulta.assert_not_called()
        self.assertIn("Volviendo al menú principal", salida)
        self.assertEqual(salida.count("=== SOLICITUDES ==="), 1)

    def test_cero_vuelve_a_solicitudes_sin_consultar(self):
        with patch.object(self.repo, "listar_por_prioridad") as consulta:
            salida = self._ejecutar_menu("8", "0", "0")
            consulta.assert_not_called()
        self.assertEqual(salida.count("=== SOLICITUDES ==="), 2)
        self.assertNotIn("Error:", salida)

    def test_el_servicio_rechaza_una_prioridad_ajena_al_catalogo(self):
        with patch.object(self.repo, "listar_por_prioridad") as consulta:
            for valor in ("Urgente", "", None):
                with self.subTest(valor=valor), self.assertRaises(ErrorValidacion):
                    self.servicio.listar_por_prioridad(valor, self.operador)
            consulta.assert_not_called()

    def test_rechaza_sesion_ausente_usuario_inactivo_y_perfil_sin_permiso(self):
        self.operador.activo = False
        self.admin.perfil = "Invitado"
        with patch.object(self.repo, "listar_por_prioridad") as consulta:
            for usuario in (None, self.operador, self.admin):
                with self.subTest(usuario=usuario), self.assertRaises(ErrorPermiso):
                    self.servicio.listar_por_prioridad("Alta", usuario)
            consulta.assert_not_called()

    def test_baja_muestra_la_marca_de_cancelacion_sin_alterar_el_historial(self):
        cancelada = next(s for s in self.servicio.listar() if s.cancelada)
        antes = len(self.servicio.listar_historial(cancelada.id))
        self.assertIn("[CANCELADA]", self._ejecutar_menu("8", "1", "0"))
        self.assertEqual(len(self.servicio.listar_historial(cancelada.id)), antes)

    def test_registro_conserva_los_campos_tras_una_prioridad_invalida(self):
        salida = self._ejecutar_menu("1", "Ana", "Sin señal", "1", "9", "3", "0")
        self.assertIn("registrada.", salida)
        ultima = self.servicio.listar()[-1]
        self.assertEqual((ultima.solicitante, ultima.descripcion, ultima.prioridad),
                         ("Ana", "Sin señal", "Alta"))

    def test_volver_al_registrar_o_cambiar_estado_no_guarda_cambios(self):
        antes = len(self.servicio.listar())
        solicitud = self.servicio.listar()[0]
        historial = len(self.servicio.listar_historial(solicitud.id))
        salida = self._ejecutar_menu("1", "Ana", "Prueba", "0",
                                     "1", "Ana", "Prueba", "1", "0",
                                     "6", str(solicitud.id), "0", "0")
        self.assertNotIn("Error:", salida)
        self.assertEqual(len(self.servicio.listar()), antes)
        self.assertEqual(len(self.servicio.listar_historial(solicitud.id)), historial)

    def test_al_modificar_cero_mantiene_los_valores(self):
        original = self.servicio.listar()[0]
        salida = self._ejecutar_menu("4", str(original.id), "", "", "0", "0", "0")
        actual = self.servicio.buscar_por_id(original.id)
        self.assertEqual(salida.count("0. Mantener el valor actual"), 2)
        self.assertEqual(actual.categoria_id, original.categoria_id)
        self.assertEqual(actual.prioridad, original.prioridad)


if __name__ == "__main__":
    unittest.main()
