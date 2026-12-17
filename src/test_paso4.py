# test_paso4.py: registro de tiempo de trabajo.
# Ejecutar desde src:   py -m unittest test_paso4 -v
import unittest
from datetime import date, timedelta
from unittest import mock

from dominio.proyecto import Proyecto
from dominio.registro_tiempo import RegistroTiempo
from empleado import Empleado
from persistencia.conexion import ErrorIntegridad
from persistencia.empleado_dao import EmpleadoDAO
from persistencia.registro_tiempo_dao import RegistroTiempoDAO
from persistencia.semilla import sembrar
from presentacion import menu_empleados, menu_tiempo
from servicios import proyectos as srv_proy
from servicios import tiempo as srv
from test_ecotech import Base


class TestDominio(unittest.TestCase):
    def test_validaciones(self):
        r = RegistroTiempo("2025-10-06", "4.5", "  Diseño   web ", Proyecto("Portal"))
        self.assertEqual((r.fecha, r.horas, r.descripcion, r.obtener_horas()),
                         (date(2025, 10, 6), 4.5, "Diseño web", 4.5))
        for horas in (0, -1, 25, "abc", None, True, float("nan")):
            with self.assertRaises(ValueError):
                RegistroTiempo.validar_horas(horas)
        with self.assertRaises(ValueError):
            RegistroTiempo.validar_fecha(date.today() + timedelta(days=1))
        with self.assertRaises(ValueError):
            RegistroTiempo.validar_fecha("06/10/2025")
        with self.assertRaises(ValueError):
            RegistroTiempo("2025-10-06", 2, "", "no es un proyecto")

    def test_empleado_registra_horas(self):
        e = Empleado("ana lopez", "ana@mail.cl")
        r = e.registrar_horas("2025-10-06", 3, "Reunión", Proyecto("Portal"))
        self.assertEqual(e.registros, [r])
        e.registros.clear()
        self.assertEqual(len(e.registros), 1)          # la lista es una copia
        with self.assertRaises(ValueError):
            e.registrar_horas("2025-10-06", 99, "", Proyecto("Portal"))
        self.assertEqual(len(e.registros), 1)          # lo inválido no se guarda


class TestServicio(Base):
    def test_semilla_con_horas_y_repetible(self):
        registros, total = srv.mis_horas(self.ana)
        self.assertEqual([r.descripcion for r in registros],
                         ["Diseño de pantallas", "Pruebas de formularios"])
        self.assertEqual(total, 7.5)
        sembrar()
        sembrar()
        self.assertEqual(self.contar("registro_tiempo"), 3)

    def test_registrar_horas_propias(self):
        r = srv.registrar_horas(self.ana, 1, "2025-10-08", 2, "Revisión")
        self.assertIsNotNone(r.id)
        registros, total = srv.mis_horas(self.ana)
        self.assertEqual((len(registros), total), (3, 9.5))
        self.assertEqual(registros[-1].proyecto.nombre, "Portal Web EcoTech")

    def test_no_registra_en_proyecto_ajeno(self):
        with self.assertRaises(ValueError):
            srv.registrar_horas(self.ana, 2, "2025-10-08", 2)      # Ana no está en Migración
        with self.assertRaises(ValueError):
            srv.registrar_horas(self.ana, 999, "2025-10-08", 2)    # proyecto inexistente
        self.assertEqual(self.contar("registro_tiempo"), 3)

    def test_horas_invalidas_no_se_guardan(self):
        for horas in (0, 30, "mucho"):
            with self.assertRaises(ValueError):
                srv.registrar_horas(self.ana, 1, "2025-10-08", horas)
        with self.assertRaises(ValueError):
            srv.registrar_horas(self.ana, 1, date.today() + timedelta(days=2), 2)
        self.assertEqual(self.contar("registro_tiempo"), 3)

    def test_sin_sesion(self):
        for accion in (lambda: srv.registrar_horas(None, 1, "2025-10-08", 2),
                       lambda: srv.mis_horas(None),
                       lambda: srv.mis_proyectos(None)):
            with self.assertRaises(PermissionError):
                accion()

    def test_horas_por_proyecto_solo_admin(self):
        proyecto, filas = srv.horas_de_proyecto(self.admin, 1)
        self.assertEqual(proyecto.nombre, "Portal Web EcoTech")
        self.assertEqual(filas, [("Ana Lopez", 7.5)])
        self.assertEqual(srv.horas_de_proyecto(self.admin, 3)[1], [])        # sin horas
        self.assertEqual(srv.horas_de_proyecto(self.admin, 999), (None, []))  # ausente
        with self.assertRaises(PermissionError):
            srv.horas_de_proyecto(self.ana, 1)

    def test_con_horas_no_se_elimina_el_proyecto_ni_el_empleado(self):
        srv_proy.quitar_empleado(self.admin, 2, 1)
        srv_proy.quitar_empleado(self.admin, 3, 1)
        srv_proy.quitar_empleado(self.admin, 4, 1)         # Portal queda sin empleados
        with self.assertRaises(ErrorIntegridad):
            srv_proy.eliminar_proyecto(self.admin, 1)      # pero tiene horas registradas
        with self.assertRaises(ErrorIntegridad):
            EmpleadoDAO.eliminar(2)                        # Ana tiene horas registradas

    def test_total_horas(self):
        self.assertEqual(RegistroTiempoDAO.total_horas(2), 7.5)
        self.assertEqual(RegistroTiempoDAO.total_horas(2, 1), 7.5)
        self.assertEqual(RegistroTiempoDAO.total_horas(2, 2), 0.0)
        self.assertEqual(RegistroTiempoDAO.total_horas(5), 0.0)


class TestMenu(Base):
    def _correr(self, funcion, usuario, entradas):
        with mock.patch("builtins.input", side_effect=entradas), \
             mock.patch("builtins.print") as imprimir:
            funcion(usuario)
        return " ".join(str(c.args[0]) for c in imprimir.call_args_list if c.args)

    def test_registrar_y_ver(self):
        texto = self._correr(menu_tiempo.registrar_horas, self.ana, ["1", "2.5", "2025-10-09", "Soporte"])
        self.assertIn("Horas registradas", texto)
        texto = self._correr(menu_tiempo.ver_mis_horas, self.ana, [])
        self.assertIn("Total: 10 horas", texto)

    def test_horas_invalidas_se_vuelven_a_pedir(self):
        texto = self._correr(menu_tiempo.registrar_horas, self.ana, ["1", "abc", "2", "", ""])
        self.assertIn("Horas trabajadas inválido", texto)
        self.assertIn("Horas registradas", texto)

    def test_empleado_sin_proyectos(self):
        marta = srv_proy.quitar_empleado(self.admin, 4, 1)
        texto = self._correr(menu_tiempo.registrar_horas, self.ana_marta(), [])
        self.assertIn("No estás asignado a ningún proyecto", texto)

    def ana_marta(self):
        from servicios.autenticacion import registrar_usuario
        return registrar_usuario("marta_r", "Marta2026!", 4)

    def test_empleado_escribe_horas_por_proyecto_a_mano(self):
        with mock.patch("builtins.input", side_effect=["16", "3", "0", "0"]), \
             mock.patch("builtins.print") as imprimir:
            menu_empleados.menu_empleados(self.ana)
        textos = " ".join(str(c.args[0]) for c in imprimir.call_args_list if c.args)
        self.assertIn("Permiso denegado", textos)
        self.assertNotIn("Horas por proyecto", textos)


if __name__ == "__main__":
    unittest.main(verbosity=2)
