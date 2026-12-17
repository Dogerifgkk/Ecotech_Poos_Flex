# test_paso1.py: pruebas de los atributos completos de Empleado.
# Ejecutar desde src:   py -m unittest test_paso1 -v
import os
import sqlite3
import unittest
from datetime import date
from unittest import mock

from empleado import Empleado
from persistencia.crear_bd import crear_tablas
from persistencia.empleado_dao import EmpleadoDAO
from presentacion import menu_empleados
from servicios import empleados as srv
from test_ecotech import Base


class TestValidadores(unittest.TestCase):
    def test_telefono(self):
        self.assertEqual(Empleado.validar_telefono(" +56  9 1234 5678 "), "+56 9 1234 5678")
        self.assertEqual(Empleado.validar_telefono(""), "")          # opcional
        for malo in ("12345", "abc12345678", "1" * 20):
            with self.assertRaises(ValueError):
                Empleado.validar_telefono(malo)

    def test_direccion(self):
        self.assertEqual(Empleado.validar_direccion("  Av.   Matta  890 "), "Av. Matta 890")
        with self.assertRaises(ValueError):
            Empleado.validar_direccion("x" * 151)

    def test_fecha(self):
        self.assertEqual(Empleado.validar_fecha("2024-03-01"), date(2024, 3, 1))
        self.assertEqual(Empleado.validar_fecha(date(2024, 3, 1)), date(2024, 3, 1))
        for mala in ("01-03-2024", "2024-13-40", "", None, 5):
            with self.assertRaises(ValueError):
                Empleado.validar_fecha(mala)

    def test_salario(self):
        self.assertEqual(Empleado.validar_salario("950000"), 950000.0)
        for malo in ("abc", -1, float("nan"), float("inf"), True, None):
            with self.assertRaises(ValueError):
                Empleado.validar_salario(malo)

    def test_setters_validan(self):
        e = Empleado("ana lopez", "ana@mail.cl", telefono="+56 9 1234 5678", salario=1000)
        with self.assertRaises(ValueError):
            e.salario = -5
        with self.assertRaises(ValueError):
            e.fecha_inicio_contrato = "mañana"
        self.assertEqual(e.salario, 1000.0)


class TestPersistenciaAtributos(Base):
    def test_semilla_guarda_los_atributos(self):
        ana = EmpleadoDAO.buscar_por_correo("ana@ecotech.cl")
        self.assertEqual(ana.telefono, "+56 9 1234 5678")
        self.assertEqual(ana.direccion, "Calle Los Aromos 123, Ñuñoa")
        self.assertEqual(ana.fecha_inicio_contrato, date(2023, 5, 15))
        self.assertEqual(ana.salario, 950000.0)

    def test_registrar_con_todos_los_datos(self):
        nuevo = srv.registrar_empleado(
            self.admin, "carla vera", "carla@ecotech.cl", direccion="Av. Sur 10",
            telefono="+56 9 4444 3333", fecha_inicio_contrato="2025-06-01", salario=1200000)
        leido = EmpleadoDAO.buscar_por_id(nuevo.id)
        self.assertEqual(
            (leido.direccion, leido.telefono, leido.fecha_inicio_contrato, leido.salario),
            ("Av. Sur 10", "+56 9 4444 3333", date(2025, 6, 1), 1200000.0))

    def test_registrar_sin_datos_opcionales(self):
        nuevo = srv.registrar_empleado(self.admin, "sin extras", "extras@ecotech.cl")
        leido = EmpleadoDAO.buscar_por_id(nuevo.id)
        self.assertEqual((leido.direccion, leido.telefono, leido.salario), ("", "", 0.0))
        self.assertEqual(leido.fecha_inicio_contrato, date.today())

    def test_actualizar_varios_atributos(self):
        pedro = EmpleadoDAO.buscar_por_correo("pedro@ecotech.cl")
        self.assertEqual(srv.actualizar_empleado(
            self.admin, pedro, salario=990000, direccion="Nueva 77"), 1)
        leido = EmpleadoDAO.buscar_por_id(pedro.id)
        self.assertEqual((leido.salario, leido.direccion), (990000.0, "Nueva 77"))

    def test_actualizar_invalido_no_cambia_nada(self):
        pedro = EmpleadoDAO.buscar_por_correo("pedro@ecotech.cl")
        with self.assertRaises(ValueError):
            srv.actualizar_empleado(self.admin, pedro, direccion="Cambio", salario=-9)
        self.assertEqual(pedro.direccion, "")                       # se restauró en memoria
        self.assertEqual(EmpleadoDAO.buscar_por_id(pedro.id).direccion, "")   # y en la BD
        with self.assertRaises(ValueError):
            srv.actualizar_empleado(self.admin, pedro, id=99)       # campo no editable
        with self.assertRaises(ValueError):
            srv.actualizar_empleado(self.admin, pedro, correo="ana@ecotech.cl")  # repetido

    def test_empleado_no_actualiza(self):
        pedro = EmpleadoDAO.buscar_por_correo("pedro@ecotech.cl")
        with self.assertRaises(PermissionError):
            srv.actualizar_empleado(self.ana, pedro, salario=1)
        self.assertEqual(EmpleadoDAO.buscar_por_id(pedro.id).salario, 850000.0)

    def test_migracion_de_empleados_antiguos(self):
        os.environ["DB_NAME"] = os.path.join(self._dir.name, "antigua_empleado.db")
        con = sqlite3.connect(os.environ["DB_NAME"])
        con.execute("CREATE TABLE departamento (id INTEGER PRIMARY KEY AUTOINCREMENT, "
                    "nombre TEXT NOT NULL, descripcion TEXT)")
        con.execute("CREATE TABLE empleado (id INTEGER PRIMARY KEY AUTOINCREMENT, "
                    "nombre TEXT NOT NULL, correo TEXT NOT NULL, departamento_id INTEGER)")
        con.execute("INSERT INTO empleado (nombre, correo) VALUES ('Viejo Dato', 'viejo@mail.cl')")
        con.commit()
        con.close()
        crear_tablas()
        crear_tablas()                                  # repetir no rompe nada
        viejo = EmpleadoDAO.buscar_por_correo("viejo@mail.cl")
        self.assertEqual((viejo.nombre, viejo.salario, viejo.telefono), ("Viejo Dato", 0.0, ""))
        self.assertEqual(viejo.fecha_inicio_contrato, date.today())


class TestMenu(Base):
    def test_crear_empleado_desde_el_menu(self):
        entradas = ["marcos diaz", "marcos@ecotech.cl", "Av. Norte 5",
                    "+56 9 1111 2222", "2025-01-10", "1000000"]
        with mock.patch("builtins.input", side_effect=entradas), \
             mock.patch("builtins.print"):
            menu_empleados.crear_empleado(self.admin)
        marcos = EmpleadoDAO.buscar_por_correo("marcos@ecotech.cl")
        self.assertEqual((marcos.nombre, marcos.salario, marcos.fecha_inicio_contrato),
                         ("Marcos Diaz", 1000000.0, date(2025, 1, 10)))

    def test_dato_invalido_se_repite_solo_ese_campo(self):
        # salario "abc" se rechaza y se vuelve a pedir; luego "500000" es válido
        entradas = ["rosa leal", "rosa@ecotech.cl", "", "", "", "abc", "500000"]
        with mock.patch("builtins.input", side_effect=entradas), \
             mock.patch("builtins.print") as imprimir:
            menu_empleados.crear_empleado(self.admin)
        textos = " ".join(str(c.args[0]) for c in imprimir.call_args_list if c.args)
        self.assertIn("Salario inválido", textos)
        self.assertEqual(EmpleadoDAO.buscar_por_correo("rosa@ecotech.cl").salario, 500000.0)

    def test_actualizar_salario_desde_el_menu(self):
        # id 5 = Pedro; opción 5 = salario; valor 777000
        with mock.patch("builtins.input", side_effect=["5", "5", "777000"]), \
             mock.patch("builtins.print"):
            menu_empleados.actualizar_empleado(self.admin)
        self.assertEqual(EmpleadoDAO.buscar_por_id(5).salario, 777000.0)

    def test_mi_ficha_muestra_todo(self):
        with mock.patch("builtins.print") as imprimir:
            menu_empleados.mi_ficha(self.ana)
        textos = " ".join(str(c.args[0]) for c in imprimir.call_args_list if c.args)
        for dato in ("ana@ecotech.cl", "+56 9 1234 5678", "2023-05-15", "950,000", "Soporte"):
            self.assertIn(dato, textos)


if __name__ == "__main__":
    unittest.main(verbosity=2)
