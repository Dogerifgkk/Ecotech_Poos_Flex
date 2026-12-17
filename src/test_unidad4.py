# test_unidad4.py: revisión, corrección, cierre y resumen de horas (Unidad 4).
# Ejecutar desde la carpeta src:   py -m unittest test_unidad4 -v
import os
import tempfile
import unittest
from datetime import date
from unittest import mock

import bcrypt

os.environ["DB_ENGINE"] = "sqlite"

from dominio.proyecto import Proyecto                          # noqa: E402
from persistencia.crear_bd import crear_tablas                 # noqa: E402
from persistencia.proyecto_dao import ProyectoDAO              # noqa: E402
from persistencia.registro_tiempo_dao import RegistroTiempoDAO  # noqa: E402
from persistencia.semilla import sembrar                       # noqa: E402
from servicios import proyectos as srv_proyectos               # noqa: E402
from servicios import tiempo as srv                            # noqa: E402
from servicios.autenticacion import autenticar                 # noqa: E402

_GENSALT_REAL = bcrypt.gensalt
FECHA = "2025-12-01"


class Base(unittest.TestCase):
    def setUp(self):
        rapido = mock.patch("servicios.autenticacion.bcrypt.gensalt",
                            lambda: _GENSALT_REAL(rounds=4))
        rapido.start()
        self.addCleanup(rapido.stop)
        self._dir = tempfile.TemporaryDirectory()
        self.addCleanup(self._dir.cleanup)
        os.environ["DB_NAME"] = os.path.join(self._dir.name, "unidad4.db")
        crear_tablas()
        sembrar()
        self.admin = autenticar("admin", "Admin2026!")
        self.ana = autenticar("ana_lopez", "Ana2026!")
        self.luis = autenticar("luis_perez", "Luis2026!")

    def proyecto_nuevo(self):
        proyecto = ProyectoDAO.insertar(Proyecto("Proyecto prueba", "Demo", date(2025, 11, 1)))
        ProyectoDAO.asignar(self.ana.empleado_id, proyecto.id)
        ProyectoDAO.asignar(self.luis.empleado_id, proyecto.id)
        return proyecto.id

    def registrar(self, usuario, id_proyecto, horas=2):
        return srv.registrar_horas(usuario, id_proyecto, FECHA, horas, "trabajo")

    def estado_en_bd(self, id_registro):
        return RegistroTiempoDAO.buscar_por_id(id_registro).estado


class TestRevision(Base):
    def test_empleado_no_aprueba_ni_rechaza(self):
        registro = self.registrar(self.ana, self.proyecto_nuevo())
        with self.assertRaises(PermissionError):
            srv.aprobar_registro(self.ana, registro.id)
        with self.assertRaises(PermissionError):
            srv.rechazar_registro(self.ana, registro.id, "motivo")
        self.assertEqual(self.estado_en_bd(registro.id), "pendiente")

    def test_rechazo_exige_motivo(self):
        registro = self.registrar(self.ana, self.proyecto_nuevo())
        with self.assertRaises(ValueError):
            srv.rechazar_registro(self.admin, registro.id, "   ")
        self.assertEqual(self.estado_en_bd(registro.id), "pendiente")

    def test_rechazo_visible_para_el_empleado_con_motivo(self):
        registro = self.registrar(self.ana, self.proyecto_nuevo())
        srv.rechazar_registro(self.admin, registro.id, "Horas duplicadas")
        registros, total = srv.mis_horas(self.ana)
        propio = next(r for r in registros if r.id == registro.id)
        self.assertEqual(propio.estado, "rechazado")
        self.assertEqual(propio.motivo_rechazo, "Horas duplicadas")
        self.assertEqual(total, 0.0)

    def test_corregir_rechazado_lo_reenvia_a_pendiente(self):
        registro = self.registrar(self.ana, self.proyecto_nuevo(), horas=2)
        srv.rechazar_registro(self.admin, registro.id, "Horas de más")
        srv.corregir_rechazado(self.ana, registro.id, FECHA, 3, "corregido")
        guardado = RegistroTiempoDAO.buscar_por_id(registro.id)
        self.assertEqual((guardado.estado, guardado.horas, guardado.motivo_rechazo),
                         ("pendiente", 3.0, ""))

    def test_no_corrige_registro_ajeno_ni_aprobado(self):
        id_proyecto = self.proyecto_nuevo()
        ajeno = self.registrar(self.luis, id_proyecto)
        srv.rechazar_registro(self.admin, ajeno.id, "Revisar")
        with self.assertRaises(ValueError):
            srv.corregir_rechazado(self.ana, ajeno.id, FECHA, 3)
        propio = self.registrar(self.ana, id_proyecto)
        srv.aprobar_registro(self.admin, propio.id)
        with self.assertRaises(ValueError):
            srv.corregir_rechazado(self.ana, propio.id, FECHA, 3)
        self.assertEqual(self.estado_en_bd(propio.id), "aprobado")

    def test_no_aprueba_dos_veces(self):
        registro = self.registrar(self.ana, self.proyecto_nuevo())
        srv.aprobar_registro(self.admin, registro.id)
        with self.assertRaises(ValueError):
            srv.aprobar_registro(self.admin, registro.id)
        self.assertEqual(self.estado_en_bd(registro.id), "aprobado")


class TestCierre(Base):
    def test_empleado_no_cierra(self):
        with self.assertRaises(PermissionError):
            srv_proyectos.cerrar_proyecto(self.ana, self.proyecto_nuevo())

    def test_cierre_rechazado_con_pendientes(self):
        id_proyecto = self.proyecto_nuevo()
        self.registrar(self.ana, id_proyecto)
        with self.assertRaises(ValueError):
            srv_proyectos.cerrar_proyecto(self.admin, id_proyecto)
        self.assertFalse(ProyectoDAO.buscar_por_id(id_proyecto).esta_cerrado)

    def test_cierre_valido_bloquea_cambios_y_conserva_datos(self):
        id_proyecto = self.proyecto_nuevo()
        aprobado = self.registrar(self.ana, id_proyecto)
        rechazado = self.registrar(self.luis, id_proyecto, horas=4)
        srv.aprobar_registro(self.admin, aprobado.id)
        srv.rechazar_registro(self.admin, rechazado.id, "Sin soporte")
        srv_proyectos.cerrar_proyecto(self.admin, id_proyecto)

        self.assertEqual(ProyectoDAO.buscar_por_id(id_proyecto).estado, "cerrado")
        with self.assertRaises(ValueError):
            self.registrar(self.ana, id_proyecto)
        with self.assertRaises(ValueError):
            srv.corregir_rechazado(self.luis, rechazado.id, FECHA, 1)
        self.assertEqual(self.estado_en_bd(rechazado.id), "rechazado")
        registros, total = srv.mis_horas(self.luis)
        self.assertIn("rechazado", [r.estado for r in registros if r.id == rechazado.id])
        self.assertEqual(total, 0.0)

    def test_no_cierra_dos_veces(self):
        id_proyecto = self.proyecto_nuevo()
        srv_proyectos.cerrar_proyecto(self.admin, id_proyecto)
        with self.assertRaises(ValueError):
            srv_proyectos.cerrar_proyecto(self.admin, id_proyecto)


class TestProteccionHeredada(Base):
    def cerrado(self):
        id_proyecto = self.proyecto_nuevo()
        srv_proyectos.cerrar_proyecto(self.admin, id_proyecto)
        return id_proyecto

    def test_cerrado_no_cambia_su_equipo(self):
        id_proyecto = self.cerrado()
        with self.assertRaises(ValueError):
            srv_proyectos.quitar_empleado(self.admin, self.ana.empleado_id, id_proyecto)
        with self.assertRaisesRegex(ValueError, "cerrado"):
            srv_proyectos.asignar_empleado(self.admin, 4, id_proyecto)
        self.assertEqual(len(ProyectoDAO.buscar_con_empleados(id_proyecto).empleados), 2)

    def test_cerrado_no_se_elimina(self):
        id_proyecto = self.cerrado()
        with self.assertRaises(ValueError):
            srv_proyectos.eliminar_proyecto(self.admin, id_proyecto)
        self.assertIsNotNone(ProyectoDAO.buscar_por_id(id_proyecto))

    def test_revision_de_registro_en_proyecto_cerrado_se_rechaza(self):
        id_proyecto = self.proyecto_nuevo()
        registro = self.registrar(self.ana, id_proyecto)
        srv.aprobar_registro(self.admin, registro.id)
        otro = self.registrar(self.luis, id_proyecto)
        srv.aprobar_registro(self.admin, otro.id)
        srv_proyectos.cerrar_proyecto(self.admin, id_proyecto)
        with self.assertRaises(ValueError):
            srv.rechazar_registro(self.admin, registro.id, "tarde")
        self.assertEqual(self.estado_en_bd(registro.id), "aprobado")

    def test_empleado_no_modifica_aprobado_ni_ajeno_en_la_bd(self):
        id_proyecto = self.proyecto_nuevo()
        propio = self.registrar(self.ana, id_proyecto, horas=2)
        srv.aprobar_registro(self.admin, propio.id)
        antes = RegistroTiempoDAO.buscar_por_id(propio.id)
        with self.assertRaises(ValueError):
            srv.corregir_rechazado(self.ana, propio.id, FECHA, 9, "intento")
        despues = RegistroTiempoDAO.buscar_por_id(propio.id)
        self.assertEqual((antes.horas, antes.estado), (despues.horas, despues.estado))


class TestResumen(Base):
    def test_resumen_suma_solo_aprobadas(self):
        id_proyecto = self.proyecto_nuevo()
        a1 = self.registrar(self.ana, id_proyecto, horas=2)
        a2 = self.registrar(self.ana, id_proyecto, horas=4)
        l1 = self.registrar(self.luis, id_proyecto, horas=5)
        srv.aprobar_registro(self.admin, a1.id)
        srv.rechazar_registro(self.admin, a2.id, "Duplicado")
        srv.aprobar_registro(self.admin, l1.id)
        self.registrar(self.ana, id_proyecto, horas=1)      # queda pendiente

        _, filas = srv.resumen_proyecto(self.admin, id_proyecto)
        self.assertEqual(dict(filas), {"Ana Lopez": 2.0, "Luis Perez": 5.0})
        self.assertEqual(sum(t for _, t in filas), 7.0)

    def test_resumen_sin_aprobadas_total_cero(self):
        id_proyecto = self.proyecto_nuevo()
        self.registrar(self.ana, id_proyecto)
        _, filas = srv.resumen_proyecto(self.admin, id_proyecto)
        self.assertEqual(filas, [("Ana Lopez", 0.0), ("Luis Perez", 0.0)])

    def test_resumen_solo_admin(self):
        with self.assertRaises(PermissionError):
            srv.resumen_proyecto(self.ana, self.proyecto_nuevo())

    def test_resumen_de_proyecto_ausente(self):
        self.assertEqual(srv.resumen_proyecto(self.admin, 999), (None, []))


class TestPersistencia(Base):
    def test_estados_y_cierre_sobreviven_al_reinicio(self):
        id_proyecto = self.proyecto_nuevo()
        registro = self.registrar(self.ana, id_proyecto)
        srv.rechazar_registro(self.admin, registro.id, "Revisar fecha")
        srv_proyectos.cerrar_proyecto(self.admin, id_proyecto)
        # Una lectura nueva desde la BD simula reiniciar el programa.
        guardado = RegistroTiempoDAO.buscar_por_id(registro.id)
        self.assertEqual((guardado.estado, guardado.motivo_rechazo), ("rechazado", "Revisar fecha"))
        self.assertEqual(guardado.revisado_por, self.admin.empleado_id)
        self.assertTrue(ProyectoDAO.buscar_por_id(id_proyecto).esta_cerrado)

    def test_crear_tablas_es_repetible(self):
        crear_tablas()
        crear_tablas()
        self.assertEqual(self.estado_en_bd(self.registrar(self.ana, self.proyecto_nuevo()).id),
                         "pendiente")


if __name__ == "__main__":
    unittest.main()
