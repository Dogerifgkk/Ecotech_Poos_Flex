# test_paso2_3.py: departamentos (leer/eliminar) y proyectos (asignar empleados).
# Ejecutar desde src:   py -m unittest test_paso2_3 -v
import os
import sqlite3
import unittest
from datetime import date
from unittest import mock

from dominio.proyecto import Proyecto
from empleado import Empleado
from persistencia.conexion import ErrorIntegridad, abrir_conexion
from persistencia.crear_bd import crear_tablas
from persistencia.departamento_dao import DepartamentoDAO
from persistencia.empleado_dao import EmpleadoDAO
from persistencia.proyecto_dao import ProyectoDAO
from persistencia.semilla import sembrar
from presentacion import menu_empleados, menu_proyectos
from servicios import empleados as srv_emp
from servicios import proyectos as srv
from test_ecotech import Base


class TestDepartamentos(Base):
    def test_leer_departamento(self):
        d = srv_emp.buscar_departamento(self.admin, 1)
        self.assertEqual(d.nombre, "Soporte")
        self.assertIsNone(srv_emp.buscar_departamento(self.admin, 999))

    def test_eliminar_departamento_vacio(self):
        self.assertEqual(srv_emp.eliminar_departamento(self.admin, 4), 1)   # Finanzas
        self.assertIsNone(DepartamentoDAO.buscar_por_id(4))
        self.assertEqual(srv_emp.eliminar_departamento(self.admin, 4), 0)   # ya no existe

    def test_no_se_elimina_un_departamento_con_empleados(self):
        with self.assertRaises(ErrorIntegridad):
            srv_emp.eliminar_departamento(self.admin, 1)                    # Soporte
        self.assertIsNotNone(DepartamentoDAO.buscar_por_id(1))
        self.assertEqual(len(DepartamentoDAO.buscar_con_empleados(1).empleados), 2)

    def test_eliminar_tras_reasignar(self):
        marta = EmpleadoDAO.buscar_por_correo("marta@ecotech.cl")
        soporte = DepartamentoDAO.buscar_por_id(1)
        srv_emp.asignar_departamento(self.admin, marta, soporte)
        self.assertEqual(srv_emp.eliminar_departamento(self.admin, 2), 1)   # Ventas ya vacío

    def test_empleado_no_puede(self):
        with self.assertRaises(PermissionError):
            srv_emp.eliminar_departamento(self.ana, 4)
        with self.assertRaises(PermissionError):
            srv_emp.buscar_departamento(self.ana, 1)
        self.assertIsNotNone(DepartamentoDAO.buscar_por_id(4))

    def test_menu_eliminar_con_confirmacion(self):
        with mock.patch("builtins.input", side_effect=["4", "n"]), mock.patch("builtins.print"):
            menu_empleados.eliminar_departamento(self.admin)
        self.assertIsNotNone(DepartamentoDAO.buscar_por_id(4))              # canceló
        with mock.patch("builtins.input", side_effect=["4", "s"]), mock.patch("builtins.print"):
            menu_empleados.eliminar_departamento(self.admin)
        self.assertIsNone(DepartamentoDAO.buscar_por_id(4))                 # confirmó

    def test_menu_eliminar_con_empleados_explica(self):
        with mock.patch("builtins.input", side_effect=["1", "s"]), \
             mock.patch("builtins.print") as imprimir:
            menu_empleados.eliminar_departamento(self.admin)
        textos = " ".join(str(c.args[0]) for c in imprimir.call_args_list if c.args)
        self.assertIn("tiene empleados", textos)
        self.assertIsNotNone(DepartamentoDAO.buscar_por_id(1))


class TestDominioProyecto(unittest.TestCase):
    def test_validaciones(self):
        p = Proyecto("  Portal   Web ", "x" * 10, "2025-03-01")
        self.assertEqual((p.nombre, p.fecha_inicio), ("Portal Web", date(2025, 3, 1)))
        for malo in ("a", "", "x" * 101, 5):
            with self.assertRaises(ValueError):
                Proyecto(malo)
        with self.assertRaises(ValueError):
            Proyecto("Valido", "d" * 256)
        with self.assertRaises(ValueError):
            Proyecto("Valido", fecha_inicio="31/12/2025")

    def test_relacion_en_los_dos_lados_sin_duplicar(self):
        p = Proyecto("Portal")
        e = Empleado("ana lopez", "ana@mail.cl")
        p.agregar_empleado(e)
        p.agregar_empleado(e)
        self.assertEqual(len(p.empleados), 1)
        self.assertEqual(e.proyectos, [p])
        p.quitar_empleado(e)
        self.assertEqual((p.empleados, e.proyectos), ([], []))

    def test_listas_son_copias(self):
        p = Proyecto("Portal")
        e = Empleado("ana lopez", "ana@mail.cl")
        p.agregar_empleado(e)
        p.empleados.clear()
        e.proyectos.clear()
        self.assertEqual(len(p.empleados), 1)
        self.assertEqual(len(e.proyectos), 1)


class TestProyectos(Base):
    def test_semilla_con_proyectos_y_repetible(self):
        nombres = [p.nombre for p in ProyectoDAO.listar()]
        self.assertEqual(nombres, ["Portal Web EcoTech", "Migración a la Nube", "Proyecto sin equipo"])
        antes = self.contar("empleado_proyecto")
        sembrar()
        sembrar()
        self.assertEqual(self.contar("empleado_proyecto"), antes)
        self.assertEqual(self.contar("proyecto"), 3)

    def test_reconstruye_proyecto_con_empleados(self):
        p = srv.consultar_proyecto(self.admin, 1)
        self.assertEqual(sorted(e.nombre for e in p.empleados), ["Ana Lopez", "Luis Perez", "Marta Rojas"])
        self.assertEqual(p.fecha_inicio, date(2025, 3, 1))
        self.assertEqual(srv.consultar_proyecto(self.admin, 3).empleados, [])   # vacío
        self.assertIsNone(srv.consultar_proyecto(self.admin, 999))               # ausente

    def test_crud_proyecto(self):
        nuevo = srv.crear_proyecto(self.admin, "App Móvil", "Versión 1", "2026-01-10")
        leido = ProyectoDAO.buscar_por_id(nuevo.id)
        self.assertEqual((leido.nombre, leido.descripcion, leido.fecha_inicio),
                         ("App Móvil", "Versión 1", date(2026, 1, 10)))
        self.assertEqual(srv.eliminar_proyecto(self.admin, nuevo.id), 1)
        self.assertIsNone(ProyectoDAO.buscar_por_id(nuevo.id))
        self.assertEqual(srv.eliminar_proyecto(self.admin, nuevo.id), 0)
        with self.assertRaises(ValueError):
            srv.crear_proyecto(self.admin, "x")

    def test_asignar_y_no_duplicar(self):
        self.assertTrue(srv.asignar_empleado(self.admin, 5, 2))      # Pedro -> Migración
        self.assertFalse(srv.asignar_empleado(self.admin, 5, 2))     # repetir: no duplica
        self.assertEqual(self.contar("empleado_proyecto"), 4 + 1)   # 4 de la semilla + 1
        migracion = srv.consultar_proyecto(self.admin, 2)
        self.assertEqual(sorted(e.nombre for e in migracion.empleados), ["Luis Perez", "Pedro Soto"])
        self.assertEqual([p.nombre for p in ProyectoDAO.proyectos_de_empleado(3)],
                         ["Portal Web EcoTech", "Migración a la Nube"])   # un empleado, varios proyectos

    def test_asignar_ids_inexistentes(self):
        with self.assertRaises(ValueError):
            srv.asignar_empleado(self.admin, 999, 1)
        with self.assertRaises(ValueError):
            srv.asignar_empleado(self.admin, 1, 999)

    def test_quitar_empleado(self):
        self.assertTrue(srv.quitar_empleado(self.admin, 4, 1))       # Marta sale de Portal
        self.assertFalse(srv.quitar_empleado(self.admin, 4, 1))      # ya no estaba
        self.assertEqual(len(srv.consultar_proyecto(self.admin, 1).empleados), 2)

    def test_no_se_elimina_proyecto_con_empleados(self):
        with self.assertRaises(ErrorIntegridad):
            srv.eliminar_proyecto(self.admin, 1)
        self.assertIsNotNone(ProyectoDAO.buscar_por_id(1))
        self.assertEqual(srv.eliminar_proyecto(self.admin, 3), 1)    # el que no tiene equipo sí

    def test_no_se_elimina_empleado_asignado_a_proyecto(self):
        pedro = EmpleadoDAO.buscar_por_correo("pedro@ecotech.cl")
        srv.asignar_empleado(self.admin, pedro.id, 1)
        with self.assertRaises(ErrorIntegridad):
            EmpleadoDAO.eliminar(pedro.id)
        srv.quitar_empleado(self.admin, pedro.id, 1)
        self.assertEqual(EmpleadoDAO.eliminar(pedro.id), 1)

    def test_empleado_no_puede_nada(self):
        antes = self.contar("empleado_proyecto")
        for accion in (lambda: srv.crear_proyecto(self.ana, "Intruso"),
                       lambda: srv.listar_proyectos(self.ana),
                       lambda: srv.consultar_proyecto(self.ana, 1),
                       lambda: srv.eliminar_proyecto(self.ana, 3),
                       lambda: srv.asignar_empleado(self.ana, 5, 1),
                       lambda: srv.quitar_empleado(self.ana, 2, 1)):
            with self.assertRaises(PermissionError):
                accion()
        self.assertEqual(self.contar("empleado_proyecto"), antes)

    def test_migracion_crea_tablas_nuevas(self):
        os.environ["DB_NAME"] = os.path.join(self._dir.name, "sin_proyectos.db")
        con = sqlite3.connect(os.environ["DB_NAME"])
        con.execute("CREATE TABLE departamento (id INTEGER PRIMARY KEY AUTOINCREMENT, "
                    "nombre TEXT NOT NULL, descripcion TEXT)")
        con.execute("CREATE TABLE empleado (id INTEGER PRIMARY KEY AUTOINCREMENT, "
                    "nombre TEXT NOT NULL, correo TEXT NOT NULL, departamento_id INTEGER)")
        con.commit()
        con.close()
        crear_tablas()
        con = sqlite3.connect(os.environ["DB_NAME"])
        tablas = {r[0] for r in con.execute("select name from sqlite_master where type='table'")}
        con.close()
        self.assertTrue({"proyecto", "empleado_proyecto", "usuario", "indicador"} <= tablas)


class TestMenuProyectos(Base):
    def _ejecutar(self, funcion, entradas):
        with mock.patch("builtins.input", side_effect=entradas), \
             mock.patch("builtins.print") as imprimir:
            funcion(self.admin)
        return " ".join(str(c.args[0]) for c in imprimir.call_args_list if c.args)

    def test_crear_y_ver(self):
        self._ejecutar(menu_proyectos.crear_proyecto, ["App Móvil", "Versión 1", "2026-01-10"])
        nuevo = [p for p in ProyectoDAO.listar() if p.nombre == "App Móvil"][0]
        texto = self._ejecutar(menu_proyectos.ver_proyecto, [str(nuevo.id)])
        self.assertIn("no tiene empleados asignados", texto)

    def test_asignar_repetir_y_ver(self):
        self.assertIn("asignado al proyecto",
                      self._ejecutar(menu_proyectos.asignar_empleado, ["5", "2"]))
        self.assertIn("no se duplicó",
                      self._ejecutar(menu_proyectos.asignar_empleado, ["5", "2"]))
        texto = self._ejecutar(menu_proyectos.ver_proyecto, ["2"])
        self.assertIn("Pedro Soto", texto)
        self.assertIn("No existe ese proyecto",
                      self._ejecutar(menu_proyectos.ver_proyecto, ["99"]))
        self.assertIn("No existe un empleado",
                      self._ejecutar(menu_proyectos.asignar_empleado, ["99", "1"]))

    def test_eliminar_proyecto_con_equipo_explica(self):
        texto = self._ejecutar(menu_proyectos.eliminar_proyecto, ["1", "s"])
        self.assertIn("tiene empleados asignados", texto)
        self.assertIsNotNone(ProyectoDAO.buscar_por_id(1))

    def test_empleado_escribe_la_opcion_a_mano(self):
        with mock.patch("builtins.input", side_effect=["15", "0"]), \
             mock.patch("builtins.print") as imprimir:
            menu_empleados.menu_empleados(self.ana)
        textos = " ".join(str(c.args[0]) for c in imprimir.call_args_list if c.args)
        self.assertIn("Permiso denegado", textos)
        self.assertNotIn("Proyectos", textos)           # ni se mostró en su menú


if __name__ == "__main__":
    unittest.main(verbosity=2)
