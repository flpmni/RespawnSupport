

import contextlib
import inspect
import io
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import bcrypt

import datos.inicializar as modulo_inicializar
import presentacion.menu_login as modulo_menu_login
import presentacion.menu_usuarios as modulo_menu_usuarios
import servicios.usuarios as modulo_usuarios
from datos.base_datos import BaseDatos
from datos.inicializar import inicializar
from datos.usuario_repo import UsuarioRepo
from dominio.usuario import PERFILES, Usuario
from presentacion.menu_login import MenuLogin
from presentacion.menu_usuarios import MenuUsuarios
from servicios.auth import ServicioAuth
from servicios.permisos import ACCIONES, Permisos
from servicios.usuarios import ServicioUsuarios
from utils.excepciones import ErrorNoEncontrado, ErrorPermiso, ErrorValidacion

_GENSALT_ORIGINAL = bcrypt.gensalt
_PARCHE_COSTO = None


def setUpModule():
  
    global _PARCHE_COSTO
    _PARCHE_COSTO = mock.patch.object(
        bcrypt, "gensalt", lambda rounds=4, prefix=b"2b": _GENSALT_ORIGINAL(rounds=rounds, prefix=prefix)
    )
    _PARCHE_COSTO.start()


def tearDownModule():
    _PARCHE_COSTO.stop()


class BaseServicios(unittest.TestCase):

    def setUp(self):
        self.bd = BaseDatos(":memory:")
        self.addCleanup(self.bd.cerrar)
        self.repo = UsuarioRepo(self.bd)
        self.auth = ServicioAuth(self.repo)
        self.permisos = Permisos()
        self.servicio = ServicioUsuarios(self.repo, self.auth, self.permisos)

        carpeta = tempfile.TemporaryDirectory()
        self.addCleanup(carpeta.cleanup)
        datos_prueba = Path(carpeta.name) / "datos_prueba.sql"
        datos_prueba.write_text("-- sin datos de prueba en estas pruebas\n", encoding="utf-8")
        parche = mock.patch.object(modulo_inicializar, "DATOS_PRUEBA_SQL", datos_prueba)
        parche.start()
        self.addCleanup(parche.stop)
        inicializar(self.bd, self.auth)

        self.clave_jefe = "jefe-clave-1"
        self.clave_oper = "oper-clave-2"
        self.crear_usuario("jefe", self.clave_jefe, "Administrador")
        self.crear_usuario("oper", self.clave_oper, "Operador")
        self.jefe = self.repo.buscar_por_nombre("jefe")
        self.oper = self.repo.buscar_por_nombre("oper")

    def crear_usuario(self, nombre, clave, perfil, activo=True):
        hash_clave = self.auth.proteger_clave(clave)
        return self.repo.guardar(Usuario(None, nombre, hash_clave, perfil, activo))

    def datos_validos(self, **cambios):
        datos = {"nombre_usuario": "ana", "clave": "ana-clave-3", "perfil": "Operador"}
        datos.update(cambios)
        return datos


# ----------------------------------------------------------------


class TestIniciarSesion(BaseServicios):
    MENSAJE = "Usuario o clave incorrectos"

    def test_inicio_de_sesion_correcto(self):
        usuario = self.auth.iniciar_sesion("jefe", self.clave_jefe)
        self.assertIsInstance(usuario, Usuario)
        self.assertEqual(usuario.nombre_usuario, "jefe")
        self.assertEqual(usuario.perfil, "Administrador")
        self.assertIs(self.auth._usuario_actual, usuario)

    def test_clave_incorrecta(self):
        with self.assertRaises(ErrorValidacion) as ctx:
            self.auth.iniciar_sesion("jefe", "otra-clave")
        self.assertEqual(str(ctx.exception), self.MENSAJE)
        self.assertIsNone(self.auth._usuario_actual)

    def test_usuario_inexistente(self):
        with self.assertRaises(ErrorValidacion) as ctx:
            self.auth.iniciar_sesion("fantasma", "lo-que-sea")
        self.assertEqual(str(ctx.exception), self.MENSAJE)
        self.assertIsNone(self.auth._usuario_actual)

    def test_usuario_inactivo_aunque_la_clave_sea_correcta(self):
        self.crear_usuario("baja", "clave-baja", "Operador", activo=False)
        with self.assertRaises(ErrorValidacion) as ctx:
            self.auth.iniciar_sesion("baja", "clave-baja")
        self.assertEqual(str(ctx.exception), self.MENSAJE)
        self.assertIsNone(self.auth._usuario_actual)

    def test_el_mensaje_es_identico_en_los_tres_casos(self):
        self.crear_usuario("baja", "clave-baja", "Operador", activo=False)
        mensajes = set()
        for nombre, clave in (("jefe", "mala"), ("fantasma", "x"), ("baja", "clave-baja")):
            with self.assertRaises(ErrorValidacion) as ctx:
                self.auth.iniciar_sesion(nombre, clave)
            mensajes.add(str(ctx.exception))
        self.assertEqual(mensajes, {self.MENSAJE})

    def test_clave_vacia_o_nula_se_rechaza(self):
        for clave in ("", None, 123):
            with self.assertRaises(ErrorValidacion):
                self.auth.iniciar_sesion("jefe", clave)

    def test_distingue_mayusculas_de_la_clave(self):
        with self.assertRaises(ErrorValidacion):
            self.auth.iniciar_sesion("jefe", self.clave_jefe.upper())

    def test_usuarios_creados_por_inicializar_pueden_iniciar_sesion(self):
        for nombre, clave, perfil in modulo_inicializar.USUARIOS_DE_PRUEBA:
            usuario = self.auth.iniciar_sesion(nombre, clave)
            self.assertEqual(usuario.perfil, perfil)

    def test_cerrar_sesion_limpia_la_sesion(self):
        self.auth.iniciar_sesion("jefe", self.clave_jefe)
        self.auth.cerrar_sesion()
        self.assertIsNone(self.auth._usuario_actual)

    def test_cerrar_sesion_sin_sesion_no_falla(self):
        self.auth.cerrar_sesion()
        self.assertIsNone(self.auth._usuario_actual)

    def test_se_puede_iniciar_sesion_de_nuevo_despues_de_cerrar(self):
        self.auth.iniciar_sesion("jefe", self.clave_jefe)
        self.auth.cerrar_sesion()
        usuario = self.auth.iniciar_sesion("oper", self.clave_oper)
        self.assertEqual(usuario.nombre_usuario, "oper")


class TestHashes(BaseServicios):
    def test_proteger_clave_devuelve_bytes_con_formato_bcrypt(self):
        hash_clave = self.auth.proteger_clave("secreta")
        self.assertIsInstance(hash_clave, bytes)
        self.assertTrue(hash_clave.startswith(b"$2b$"))
        self.assertEqual(len(hash_clave), 60)

    def test_el_hash_no_contiene_la_clave_original(self):
        self.assertNotIn(b"secreta", self.auth.proteger_clave("secreta"))

    def test_misma_clave_produce_hashes_distintos_por_la_sal(self):
        self.assertNotEqual(self.auth.proteger_clave("secreta"), self.auth.proteger_clave("secreta"))

    def test_costo_por_defecto_en_produccion_es_12(self):
        with mock.patch.object(bcrypt, "gensalt", _GENSALT_ORIGINAL):
            self.assertTrue(self.auth.proteger_clave("secreta").startswith(b"$2b$12$"))

    def test_verificar_clave_correcta(self):
        hash_clave = self.auth.proteger_clave("secreta")
        self.assertIs(self.auth.verificar_clave("secreta", hash_clave), True)

    def test_verificar_clave_incorrecta(self):
        hash_clave = self.auth.proteger_clave("secreta")
        self.assertIs(self.auth.verificar_clave("Secreta", hash_clave), False)
        self.assertIs(self.auth.verificar_clave("", hash_clave), False)

    def test_claves_con_tildes_eñes_y_emojis(self):
        for clave in ("contraseña-ñandú", "clave con espacios", "🔒seguro🔒"):
            hash_clave = self.auth.proteger_clave(clave)
            self.assertIs(self.auth.verificar_clave(clave, hash_clave), True, clave)

    def test_verificar_con_hash_danado_o_de_tipo_incorrecto_devuelve_false(self):
        self.assertIs(self.auth.verificar_clave("x", b"esto-no-es-un-hash"), False)
        self.assertIs(self.auth.verificar_clave("x", None), False)
        self.assertIs(self.auth.verificar_clave("x", "texto"), False)

    def test_clave_de_mas_de_72_bytes(self):
        with self.assertRaises(ErrorValidacion):
            self.auth.proteger_clave("a" * 73)
        self.assertIsInstance(self.auth.proteger_clave("a" * 72), bytes)
        hash_clave = self.auth.proteger_clave("a" * 72)
        self.assertIs(self.auth.verificar_clave("a" * 73, hash_clave), False)

    def test_clave_que_no_es_texto(self):
        with self.assertRaises(ErrorValidacion):
            self.auth.proteger_clave(None)
        with self.assertRaises(ErrorValidacion):
            self.auth.proteger_clave(12345)

    def test_en_la_base_de_datos_no_queda_ninguna_clave_en_texto_plano(self):
        claves = {self.clave_jefe, self.clave_oper} | {c for _, c, _ in modulo_inicializar.USUARIOS_DE_PRUEBA}
        with self.bd.transaccion() as cursor:
            cursor.execute("SELECT nombre_usuario, hash_clave, perfil FROM usuarios")
            filas = cursor.fetchall()
        self.assertGreaterEqual(len(filas), 4)
        for fila in filas:
            for valor in tuple(fila):
                crudo = valor if isinstance(valor, bytes) else valor.encode("utf-8")
                for clave in claves:
                    self.assertNotIn(clave.encode("utf-8"), crudo)
            self.assertTrue(fila["hash_clave"].startswith(b"$2"))


# -------------------------------------------------------------------- 


class TestPermisos(BaseServicios):
    def test_constante_acciones_coincide_con_el_contrato(self):
        self.assertEqual(
            tuple(ACCIONES),
            (
                "gestionar_usuarios",
                "gestionar_categorias",
                "gestionar_solicitudes",
                "cancelar_solicitud",
                "ver_reportes",
            ),
        )

    def test_administrador_puede_todas_las_acciones(self):
        for accion in ACCIONES:
            with self.subTest(accion=accion):
                self.assertIs(self.permisos.puede(self.jefe, accion), True)

    def test_operador_solo_gestiona_solicitudes_y_ve_reportes(self):
        permitidas = {"gestionar_solicitudes", "ver_reportes"}
        for accion in ACCIONES:
            with self.subTest(accion=accion):
                self.assertIs(self.permisos.puede(self.oper, accion), accion in permitidas)

    def test_operador_no_puede_gestionar_usuarios_categorias_ni_cancelar(self):
        for accion in ("gestionar_usuarios", "gestionar_categorias", "cancelar_solicitud"):
            self.assertIs(self.permisos.puede(self.oper, accion), False)

    def test_accion_desconocida_se_deniega_incluso_al_administrador(self):
        self.assertIs(self.permisos.puede(self.jefe, "volar"), False)
        self.assertIs(self.permisos.puede(self.oper, "volar"), False)
        self.assertIs(self.permisos.puede(self.jefe, None), False)

    def test_sin_usuario_se_deniega(self):
        for accion in ACCIONES:
            self.assertIs(self.permisos.puede(None, accion), False)

    def test_perfil_desconocido_se_deniega(self):
        raro = Usuario(99, "raro", b"x", "Invitado", True)
        for accion in ACCIONES:
            self.assertIs(self.permisos.puede(raro, accion), False)


# ------------------------------------------------------------ 


class TestRegistrar(BaseServicios):
    def test_registra_un_usuario_y_devuelve_su_id(self):
        id_nuevo = self.servicio.registrar(self.datos_validos(), self.jefe)
        self.assertIsInstance(id_nuevo, int)
        usuario = self.repo.buscar_por_nombre("ana")
        self.assertEqual(usuario.id, id_nuevo)
        self.assertEqual(usuario.perfil, "Operador")
        self.assertIs(usuario.activo, True)

    def test_la_clave_queda_protegida_y_se_puede_verificar(self):
        self.servicio.registrar(self.datos_validos(), self.jefe)
        usuario = self.repo.buscar_por_nombre("ana")
        self.assertNotEqual(usuario.hash_clave, b"ana-clave-3")
        self.assertTrue(usuario.hash_clave.startswith(b"$2b$"))
        self.assertIs(self.auth.verificar_clave("ana-clave-3", usuario.hash_clave), True)

    def test_el_usuario_nuevo_puede_iniciar_sesion(self):
        self.servicio.registrar(self.datos_validos(perfil="Administrador"), self.jefe)
        usuario = self.auth.iniciar_sesion("ana", "ana-clave-3")
        self.assertEqual(usuario.perfil, "Administrador")

    def test_recorta_espacios_del_nombre_pero_no_de_la_clave(self):
        self.servicio.registrar(self.datos_validos(nombre_usuario="  ana  ", clave="  con espacios  "), self.jefe)
        usuario = self.repo.buscar_por_nombre("ana")
        self.assertIsNotNone(usuario)
        self.assertIs(self.auth.verificar_clave("  con espacios  ", usuario.hash_clave), True)
        self.assertIs(self.auth.verificar_clave("con espacios", usuario.hash_clave), False)

    def test_nombre_duplicado(self):
        self.servicio.registrar(self.datos_validos(), self.jefe)
        antes = len(self.repo.listar())
        with self.assertRaises(ErrorValidacion) as ctx:
            self.servicio.registrar(self.datos_validos(clave="otra-clave"), self.jefe)
        self.assertIn("ya existe", str(ctx.exception))
        self.assertEqual(len(self.repo.listar()), antes)

    def test_nombre_duplicado_con_espacios_sobrantes(self):
        with self.assertRaises(ErrorValidacion):
            self.servicio.registrar(self.datos_validos(nombre_usuario=" jefe "), self.jefe)

    def test_nombre_duplicado_de_un_usuario_creado_por_inicializar(self):
        with self.assertRaises(ErrorValidacion):
            self.servicio.registrar(self.datos_validos(nombre_usuario="admin"), self.jefe)

    def test_datos_invalidos_no_crean_nada(self):
        casos = {
            "nombre vacío": self.datos_validos(nombre_usuario=""),
            "nombre solo espacios": self.datos_validos(nombre_usuario="   "),
            "nombre ausente": {"clave": "x", "perfil": "Operador"},
            "nombre no es texto": self.datos_validos(nombre_usuario=123),
            "clave vacía": self.datos_validos(clave=""),
            "clave solo espacios": self.datos_validos(clave="   "),
            "clave ausente": {"nombre_usuario": "ana", "perfil": "Operador"},
            "perfil inválido": self.datos_validos(perfil="Superusuario"),
            "perfil ausente": {"nombre_usuario": "ana", "clave": "x"},
            "perfil en minúsculas": self.datos_validos(perfil="administrador"),
            "clave demasiado larga": self.datos_validos(clave="a" * 73),
            "datos nulos": None,
            "datos no es dict": ["ana", "x", "Operador"],
        }
        antes = len(self.repo.listar())
        for descripcion, datos in casos.items():
            with self.subTest(descripcion):
                with self.assertRaises(ErrorValidacion):
                    self.servicio.registrar(datos, self.jefe)
        self.assertEqual(len(self.repo.listar()), antes)

    def test_operador_no_puede_registrar(self):
        antes = len(self.repo.listar())
        with self.assertRaises(ErrorPermiso):
            self.servicio.registrar(self.datos_validos(), self.oper)
        self.assertEqual(len(self.repo.listar()), antes)

    def test_sin_actor_no_puede_registrar(self):
        with self.assertRaises(ErrorPermiso):
            self.servicio.registrar(self.datos_validos(), None)

    def test_el_permiso_se_revisa_antes_que_los_datos(self):
        with self.assertRaises(ErrorPermiso):
            self.servicio.registrar(self.datos_validos(nombre_usuario=""), self.oper)


class TestListar(BaseServicios):
    def test_lista_usuarios_activos_e_inactivos(self):
        self.crear_usuario("baja", "x", "Operador", activo=False)
        nombres = [u.nombre_usuario for u in self.servicio.listar()]
        self.assertTrue({"admin", "operador", "jefe", "oper", "baja"} <= set(nombres))

    def test_devuelve_objetos_usuario(self):
        self.assertTrue(all(isinstance(u, Usuario) for u in self.servicio.listar()))

    def test_listar_no_requiere_actor(self):
        self.assertEqual(len(inspect.signature(self.servicio.listar).parameters), 0)


class TestModificar(BaseServicios):
    def setUp(self):
        super().setUp()
        self.servicio.registrar(self.datos_validos(), self.jefe)
        self.ana = self.repo.buscar_por_nombre("ana")

    def test_cambia_el_perfil_y_lo_persiste(self):
        self.ana.perfil = "Administrador"
        self.assertIsNone(self.servicio.modificar(self.ana, self.jefe))
        self.assertEqual(self.repo.buscar_por_nombre("ana").perfil, "Administrador")

    def test_puede_reactivar_un_usuario_inactivo(self):
        self.servicio.desactivar(self.ana.id, self.jefe)
        inactiva = self.repo.buscar_por_nombre("ana")
        inactiva.activo = True
        self.servicio.modificar(inactiva, self.jefe)
        self.assertIs(self.repo.buscar_por_nombre("ana").activo, True)

    def test_solo_se_aplican_perfil_y_activo_el_resto_se_conserva(self):
        copia = Usuario(self.ana.id, "otro-nombre", b"otro-hash", "Administrador", True)
        self.servicio.modificar(copia, self.jefe)
        despues = self.repo.buscar_por_nombre("ana")
        self.assertIsNotNone(despues)
        self.assertIsNone(self.repo.buscar_por_nombre("otro-nombre"))
        self.assertEqual(despues.hash_clave, self.ana.hash_clave)
        self.assertEqual(despues.perfil, "Administrador")

    def test_la_clave_sigue_funcionando_despues_de_modificar(self):
        self.ana.perfil = "Administrador"
        self.servicio.modificar(self.ana, self.jefe)
        self.assertEqual(self.auth.iniciar_sesion("ana", "ana-clave-3").perfil, "Administrador")

    def test_perfil_invalido(self):
        self.ana.perfil = "Inventado"
        with self.assertRaises(ErrorValidacion):
            self.servicio.modificar(self.ana, self.jefe)
        self.assertEqual(self.repo.buscar_por_nombre("ana").perfil, "Operador")

    def test_activo_que_no_es_booleano(self):
        self.ana.activo = "si"
        with self.assertRaises(ErrorValidacion):
            self.servicio.modificar(self.ana, self.jefe)

    def test_usuario_nulo(self):
        with self.assertRaises(ErrorValidacion):
            self.servicio.modificar(None, self.jefe)

    def test_id_inexistente(self):
        fantasma = Usuario(9999, "fantasma", b"x", "Operador", True)
        with self.assertRaises(ErrorNoEncontrado):
            self.servicio.modificar(fantasma, self.jefe)

    def test_operador_no_puede_modificar(self):
        self.ana.perfil = "Administrador"
        with self.assertRaises(ErrorPermiso):
            self.servicio.modificar(self.ana, self.oper)
        self.assertEqual(self.repo.buscar_por_nombre("ana").perfil, "Operador")

    def test_sin_actor_no_puede_modificar(self):
        with self.assertRaises(ErrorPermiso):
            self.servicio.modificar(self.ana, None)

    def test_un_administrador_no_puede_desactivarse_a_si_mismo(self):
        self.jefe.activo = False
        with self.assertRaises(ErrorValidacion):
            self.servicio.modificar(self.jefe, self.jefe)
        self.assertIs(self.repo.buscar_por_nombre("jefe").activo, True)


class TestDesactivar(BaseServicios):
    def setUp(self):
        super().setUp()
        self.servicio.registrar(self.datos_validos(), self.jefe)
        self.ana = self.repo.buscar_por_nombre("ana")

    def test_desactiva_sin_borrar_el_registro(self):
        antes = len(self.repo.listar())
        self.assertIsNone(self.servicio.desactivar(self.ana.id, self.jefe))
        despues = self.repo.buscar_por_nombre("ana")
        self.assertIs(despues.activo, False)
        self.assertEqual(len(self.repo.listar()), antes)

    def test_un_usuario_desactivado_ya_no_puede_iniciar_sesion(self):
        self.auth.iniciar_sesion("ana", "ana-clave-3")
        self.servicio.desactivar(self.ana.id, self.jefe)
        with self.assertRaises(ErrorValidacion):
            self.auth.iniciar_sesion("ana", "ana-clave-3")

    def test_desactivar_dos_veces_no_falla(self):
        self.servicio.desactivar(self.ana.id, self.jefe)
        self.servicio.desactivar(self.ana.id, self.jefe)
        self.assertIs(self.repo.buscar_por_nombre("ana").activo, False)

    def test_id_inexistente(self):
        with self.assertRaises(ErrorNoEncontrado):
            self.servicio.desactivar(9999, self.jefe)

    def test_operador_no_puede_desactivar(self):
        with self.assertRaises(ErrorPermiso):
            self.servicio.desactivar(self.ana.id, self.oper)
        self.assertIs(self.repo.buscar_por_nombre("ana").activo, True)

    def test_sin_actor_no_puede_desactivar(self):
        with self.assertRaises(ErrorPermiso):
            self.servicio.desactivar(self.ana.id, None)

    def test_un_administrador_no_puede_desactivarse_a_si_mismo(self):
        with self.assertRaises(ErrorValidacion):
            self.servicio.desactivar(self.jefe.id, self.jefe)
        self.assertIs(self.repo.buscar_por_nombre("jefe").activo, True)

    def test_un_administrador_si_puede_desactivar_a_otro_administrador(self):
        self.crear_usuario("jefe2", "x", "Administrador")
        otro = self.repo.buscar_por_nombre("jefe2")
        self.servicio.desactivar(otro.id, self.jefe)
        self.assertIs(self.repo.buscar_por_nombre("jefe2").activo, False)


class TestRestriccionesDeArquitectura(unittest.TestCase):
    def test_el_servicio_de_usuarios_no_ejecuta_sql_directamente(self):
        fuente = inspect.getsource(modulo_usuarios)
        for prohibido in ("execute(", "sqlite3", "transaccion", "SELECT ", "INSERT ", "UPDATE "):
            self.assertNotIn(prohibido, fuente, prohibido)

    def test_constructores_posicionales_segun_el_contrato(self):
        self.assertEqual(list(inspect.signature(ServicioAuth.__init__).parameters)[1:], ["usuario_repo"])
        self.assertIsInstance(Permisos(), Permisos)
        with self.assertRaises(TypeError):
            Permisos(1)
        self.assertEqual(
            list(inspect.signature(ServicioUsuarios.__init__).parameters)[1:],
            ["usuario_repo", "auth", "permisos"],
        )

    def test_firmas_de_los_metodos_segun_el_contrato(self):
        def params(metodo):
            return list(inspect.signature(metodo).parameters)[1:]

        self.assertEqual(params(ServicioAuth.iniciar_sesion), ["nombre", "clave"])
        self.assertEqual(params(ServicioAuth.cerrar_sesion), [])
        self.assertEqual(params(ServicioAuth.proteger_clave), ["clave"])
        self.assertEqual(params(ServicioAuth.verificar_clave), ["clave", "hash"])
        self.assertEqual(params(Permisos.puede), ["usuario", "accion"])
        self.assertEqual(params(ServicioUsuarios.registrar), ["datos", "actor"])
        self.assertEqual(params(ServicioUsuarios.listar), [])
        self.assertEqual(params(ServicioUsuarios.modificar), ["usuario", "actor"])
        self.assertEqual(params(ServicioUsuarios.desactivar), ["id", "actor"])


# ------------------------------------------------------------------------ 


class BaseMenus(BaseServicios):

    def ejecutar(self, funcion, entradas=(), claves=()):
        salida = io.StringIO()
        with mock.patch("builtins.input", side_effect=list(entradas)) as mock_input, \
                mock.patch("getpass.getpass", side_effect=list(claves)) as mock_getpass, \
                contextlib.redirect_stdout(salida):
            resultado = funcion()
        self.assertEqual(mock_input.call_count, len(entradas), "el menú no consumió todas las entradas")
        self.assertEqual(mock_getpass.call_count, len(claves), "el menú no pidió todas las claves")
        self.mock_getpass = mock_getpass
        return resultado, salida.getvalue()


class TestMenuLogin(BaseMenus):
    def setUp(self):
        super().setUp()
        self.menu = MenuLogin(self.auth)

    def mostrar(self, entradas, claves=()):
        return self.ejecutar(self.menu.mostrar, entradas, claves)

    def test_login_correcto_devuelve_el_usuario(self):
        usuario, salida = self.mostrar(["1", "jefe"], [self.clave_jefe])
        self.assertIsInstance(usuario, Usuario)
        self.assertEqual(usuario.nombre_usuario, "jefe")
        self.assertIn("Bienvenido, jefe (Administrador)", salida)

    def test_salir_devuelve_none(self):
        usuario, _ = self.mostrar(["0"])
        self.assertIsNone(usuario)

    def test_clave_incorrecta_muestra_el_mensaje_y_permite_reintentar(self):
        usuario, salida = self.mostrar(["1", "jefe", "1", "jefe"], ["mala", self.clave_jefe])
        self.assertEqual(usuario.nombre_usuario, "jefe")
        self.assertIn("Usuario o clave incorrectos", salida)

    def test_usuario_inexistente(self):
        usuario, salida = self.mostrar(["1", "fantasma", "0"], ["x"])
        self.assertIsNone(usuario)
        self.assertIn("Usuario o clave incorrectos", salida)

    def test_usuario_inactivo(self):
        self.crear_usuario("baja", "clave-baja", "Operador", activo=False)
        usuario, salida = self.mostrar(["1", "baja", "0"], ["clave-baja"])
        self.assertIsNone(usuario)
        self.assertIn("Usuario o clave incorrectos", salida)

    def test_varios_intentos_fallidos_y_luego_salir(self):
        usuario, salida = self.mostrar(["1", "jefe", "1", "jefe", "1", "jefe", "0"], ["a", "b", "c"])
        self.assertIsNone(usuario)
        self.assertEqual(salida.count("Usuario o clave incorrectos"), 3)

    def test_opcion_invalida_no_cierra_el_menu(self):
        usuario, salida = self.mostrar(["9", "abc", "", "0"])
        self.assertIsNone(usuario)
        self.assertEqual(salida.count("Opción no válida"), 3)

    def test_el_nombre_se_recorta_de_espacios(self):
        usuario, _ = self.mostrar(["1", "  jefe  "], [self.clave_jefe])
        self.assertEqual(usuario.nombre_usuario, "jefe")

    def test_la_clave_se_pide_con_getpass_y_no_aparece_en_pantalla(self):
        _, salida = self.mostrar(["1", "jefe"], [self.clave_jefe])
        self.assertEqual(self.mock_getpass.call_count, 1)
        self.assertNotIn(self.clave_jefe, salida)

    def test_una_clave_incorrecta_tampoco_aparece_en_pantalla(self):
        _, salida = self.mostrar(["1", "jefe", "0"], ["secreto-equivocado"])
        self.assertNotIn("secreto-equivocado", salida)

    def test_no_abre_sesion_hasta_que_las_credenciales_son_correctas(self):
        self.mostrar(["1", "jefe", "0"], ["mala"])
        self.assertIsNone(self.auth._usuario_actual)

    def test_constructor_y_metodo_segun_el_contrato(self):
        self.assertEqual(list(inspect.signature(MenuLogin.__init__).parameters)[1:], ["auth"])
        self.assertEqual(list(inspect.signature(MenuLogin.mostrar).parameters)[1:], [])

    def test_no_accede_a_la_base_de_datos(self):
        fuente = inspect.getsource(modulo_menu_login)
        for prohibido in ("sqlite3", "execute(", "SELECT ", "INSERT ", "UPDATE ", "transaccion"):
            self.assertNotIn(prohibido, fuente, prohibido)


class TestMenuUsuarios(BaseMenus):
    def setUp(self):
        super().setUp()
        self.menu = MenuUsuarios(self.servicio)

    def mostrar(self, entradas, claves=(), actor=None):
        actor = actor or self.jefe
        resultado, salida = self.ejecutar(lambda: self.menu.mostrar(actor), entradas, claves)
        self.assertIsNone(resultado)
        return salida

    def indice_perfil(self, perfil):
        return str(PERFILES.index(perfil) + 1)

    def test_volver_cierra_el_menu(self):
        salida = self.mostrar(["0"])
        for opcion in ("1. Registrar usuario", "2. Listar usuarios", "3. Modificar usuario",
                       "4. Desactivar usuario", "0. Volver"):
            self.assertIn(opcion, salida)

    def test_opcion_invalida_no_cierra_el_menu(self):
        salida = self.mostrar(["9", "x", "", "0"])
        self.assertEqual(salida.count("Opción no válida"), 3)

    # --- registrar ---

    def test_registrar_usuario(self):
        salida = self.mostrar(
            ["1", "ana", self.indice_perfil("Operador"), "0"], ["clave-ana", "clave-ana"]
        )
        ana = self.repo.buscar_por_nombre("ana")
        self.assertIsNotNone(ana)
        self.assertEqual(ana.perfil, "Operador")
        self.assertIs(ana.activo, True)
        self.assertIs(self.auth.verificar_clave("clave-ana", ana.hash_clave), True)
        self.assertIn("registrado", salida)

    def test_registrar_pide_las_claves_con_getpass_y_no_las_muestra(self):
        salida = self.mostrar(
            ["1", "ana", self.indice_perfil("Operador"), "0"], ["clave-ana", "clave-ana"]
        )
        self.assertEqual(self.mock_getpass.call_count, 2)
        self.assertNotIn("clave-ana", salida)

    def test_registrar_con_claves_que_no_coinciden_no_crea_nada(self):
        antes = len(self.repo.listar())
        salida = self.mostrar(["1", "ana", "0"], ["una", "otra"])
        self.assertIn("no coinciden", salida)
        self.assertEqual(len(self.repo.listar()), antes)

    def test_registrar_nombre_duplicado_muestra_el_error_y_sigue(self):
        antes = len(self.repo.listar())
        salida = self.mostrar(["1", "jefe", self.indice_perfil("Operador"), "0"], ["x", "x"])
        self.assertIn("ya existe", salida)
        self.assertEqual(len(self.repo.listar()), antes)

    def test_registrar_con_nombre_vacio(self):
        salida = self.mostrar(["1", "   ", self.indice_perfil("Operador"), "0"], ["x", "x"])
        self.assertIn("obligatorio", salida)
        self.assertIsNone(self.repo.buscar_por_nombre(""))

    def test_registrar_con_perfil_invalido(self):
        for entrada in ("9", "0", "-1", "abc", "", "²"):
            with self.subTest(entrada=entrada):
                salida = self.mostrar(["1", "ana", entrada, "0"], ["x", "x"])
                self.assertIn("Error:", salida)
                self.assertIsNone(self.repo.buscar_por_nombre("ana"))

    def test_registrar_sin_permiso_muestra_el_error(self):
        salida = self.mostrar(
            ["1", "ana", self.indice_perfil("Operador"), "0"], ["x", "x"], actor=self.oper
        )
        self.assertIn("No tiene permiso", salida)
        self.assertIsNone(self.repo.buscar_por_nombre("ana"))

    # --- listar ---

    def test_listar_muestra_usuarios_y_estado_sin_el_hash(self):
        self.crear_usuario("baja", "x", "Operador", activo=False)
        salida = self.mostrar(["2", "0"])
        for texto in ("jefe", "oper", "baja", "Administrador", "Operador", "Activo", "Inactivo"):
            self.assertIn(texto, salida)
        self.assertNotIn("$2b$", salida)
        self.assertNotIn("hash", salida.lower())

    # --- modificar ---

    def crear_ana(self):
        self.servicio.registrar(self.datos_validos(), self.jefe)
        return self.repo.buscar_por_nombre("ana")

    def test_modificar_el_perfil(self):
        ana = self.crear_ana()
        salida = self.mostrar(["3", str(ana.id), self.indice_perfil("Administrador"), "", "0"])
        self.assertEqual(self.repo.buscar_por_nombre("ana").perfil, "Administrador")
        self.assertIn("modificado correctamente", salida)

    def test_modificar_el_estado_a_inactivo_y_reactivar(self):
        ana = self.crear_ana()
        self.mostrar(["3", str(ana.id), "", "2", "0"])
        self.assertIs(self.repo.buscar_por_nombre("ana").activo, False)
        self.mostrar(["3", str(ana.id), "", "1", "0"])
        self.assertIs(self.repo.buscar_por_nombre("ana").activo, True)

    def test_modificar_sin_cambios_no_toca_nada(self):
        ana = self.crear_ana()
        salida = self.mostrar(["3", str(ana.id), "", "", "0"])
        self.assertIn("No se realizaron cambios", salida)
        self.assertEqual(self.repo.buscar_por_nombre("ana").hash_clave, ana.hash_clave)

    def test_modificar_id_invalido_o_inexistente(self):
        for entrada, texto in (("abc", "número válido"), ("0", "entero positivo"),
                               ("-3", "entero positivo"), ("", "número válido"),
                               ("9999", "No existe un usuario")):
            with self.subTest(entrada=entrada):
                salida = self.mostrar(["3", entrada, "0"])
                self.assertIn(texto, salida)

    def test_modificar_con_perfil_o_estado_invalido(self):
        ana = self.crear_ana()
        salida = self.mostrar(["3", str(ana.id), "7", "0"])
        self.assertIn("perfil seleccionado no es válido", salida)
        salida = self.mostrar(["3", str(ana.id), "", "7", "0"])
        self.assertIn("estado seleccionado no es válido", salida)
        self.assertEqual(self.repo.buscar_por_nombre("ana").perfil, "Operador")

    def test_modificar_sin_permiso(self):
        ana = self.crear_ana()
        salida = self.mostrar(
            ["3", str(ana.id), self.indice_perfil("Administrador"), "", "0"], actor=self.oper
        )
        self.assertIn("No tiene permiso", salida)
        self.assertEqual(self.repo.buscar_por_nombre("ana").perfil, "Operador")

    def test_un_administrador_no_puede_desactivarse_desde_modificar(self):
        salida = self.mostrar(["3", str(self.jefe.id), "", "2", "0"])
        self.assertIn("No puede desactivar su propio usuario", salida)
        self.assertIs(self.repo.buscar_por_nombre("jefe").activo, True)

    # --- desactivar ---

    def test_desactivar_con_confirmacion(self):
        ana = self.crear_ana()
        salida = self.mostrar(["4", str(ana.id), "s", "0"])
        self.assertIs(self.repo.buscar_por_nombre("ana").activo, False)
        self.assertIn("desactivado correctamente", salida)

    def test_desactivar_cancelado(self):
        ana = self.crear_ana()
        for respuesta in ("n", "", "no", "x"):
            with self.subTest(respuesta=respuesta):
                salida = self.mostrar(["4", str(ana.id), respuesta, "0"])
                self.assertIn("Operación cancelada", salida)
                self.assertIs(self.repo.buscar_por_nombre("ana").activo, True)

    def test_desactivar_id_invalido_o_inexistente(self):
        for entrada, texto in (("abc", "número válido"), ("0", "entero positivo"),
                               ("9999", "No existe un usuario")):
            with self.subTest(entrada=entrada):
                self.assertIn(texto, self.mostrar(["4", entrada, "0"]))

    def test_desactivar_un_usuario_ya_inactivo(self):
        ana = self.crear_ana()
        self.servicio.desactivar(ana.id, self.jefe)
        salida = self.mostrar(["4", str(ana.id), "0"])
        self.assertIn("ya está inactivo", salida)

    def test_desactivarse_a_si_mismo_esta_prohibido(self):
        salida = self.mostrar(["4", str(self.jefe.id), "s", "0"])
        self.assertIn("No puede desactivar su propio usuario", salida)
        self.assertIs(self.repo.buscar_por_nombre("jefe").activo, True)

    def test_desactivar_sin_permiso(self):
        ana = self.crear_ana()
        salida = self.mostrar(["4", str(ana.id), "s", "0"], actor=self.oper)
        self.assertIn("No tiene permiso", salida)
        self.assertIs(self.repo.buscar_por_nombre("ana").activo, True)

    def test_el_usuario_desactivado_ya_no_puede_entrar_por_el_login(self):
        ana = self.crear_ana()
        self.mostrar(["4", str(ana.id), "s", "0"])
        usuario, salida = self.ejecutar(MenuLogin(self.auth).mostrar, ["1", "ana", "0"], ["ana-clave-3"])
        self.assertIsNone(usuario)
        self.assertIn("Usuario o clave incorrectos", salida)

    # --- restricciones de arquitectura ---

    def test_constructor_y_metodo_segun_el_contrato(self):
        self.assertEqual(
            list(inspect.signature(MenuUsuarios.__init__).parameters)[1:], ["servicio_usuarios"]
        )
        self.assertEqual(list(inspect.signature(MenuUsuarios.mostrar).parameters)[1:], ["usuario"])

    def test_no_accede_a_la_base_de_datos(self):
        fuente = inspect.getsource(modulo_menu_usuarios)
        for prohibido in ("sqlite3", "execute(", "SELECT ", "INSERT ", "UPDATE ", "transaccion", "bcrypt"):
            self.assertNotIn(prohibido, fuente, prohibido)


if __name__ == "__main__":
    unittest.main()