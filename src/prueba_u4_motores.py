# prueba_u4_motores.py: casos mínimos de la Evaluación Formativa 3 (Unidad 4).
# Usa el motor definido en .env (sqlite o mysql) y genera Docs/evidencia_<motor>.md.
#   py prueba_u4_motores.py                 ejecuta los casos
#   py prueba_u4_motores.py --reinicio ID   comprueba lo guardado en una corrida anterior
import os
import sys
from datetime import date, datetime
from pathlib import Path

from persistencia.conexion import abrir_conexion, obtener_motor
from persistencia.crear_bd import crear_tablas
from persistencia.proyecto_dao import ProyectoDAO
from persistencia.registro_tiempo_dao import RegistroTiempoDAO
from persistencia.semilla import sembrar
from dominio.proyecto import Proyecto
from servicios import proyectos as proy
from servicios import tiempo
from servicios.autenticacion import autenticar

FECHA = "2026-12-01"
filas = []


def version_motor():
    conexion = abrir_conexion()
    try:
        cursor = conexion.cursor()
        cursor.execute("SELECT sqlite_version()" if obtener_motor() == "sqlite"
                       else "SELECT VERSION()")
        return str(cursor.fetchone()[0])
    finally:
        conexion.close()


def lanza(tipo, accion):
    try:
        accion()
    except tipo as error:
        return True, str(error)
    except Exception as error:
        return False, f"{type(error).__name__}: {error}"
    return False, "no lanzó error"


def caso(nombre, esperado, condicion, observado):
    observado = str(observado).replace("|", "/")
    filas.append((nombre, esperado, observado, "OK" if condicion else "FALLÓ"))
    print(f"{'OK    ' if condicion else 'FALLÓ '} {nombre}: {observado}")


def estado(id_registro):
    return RegistroTiempoDAO.buscar_por_id(id_registro).estado


def sesiones():
    return (autenticar("admin", "Admin2026!"), autenticar("ana_lopez", "Ana2026!"),
            autenticar("luis_perez", "Luis2026!"))


def guardar_evidencia(extra="", sufijo=""):
    motor = obtener_motor()
    ruta = Path(__file__).resolve().parent.parent / "Docs" / f"evidencia_{motor}{sufijo}.md"
    lineas = [f"# Evidencia de pruebas · {motor} {version_motor()}",
              f"Ejecutado: {datetime.now():%Y-%m-%d %H:%M}", "",
              "| Caso | Esperado | Observado | Resultado |", "|---|---|---|---|"]
    lineas += [f"| {a} | {b} | {c} | {d} |" for a, b, c, d in filas]
    ruta.write_text("\n".join(lineas) + extra + "\n", encoding="utf-8")
    print(f"\nEvidencia guardada en {ruta}")


def corrida():
    crear_tablas()
    sembrar()
    admin, ana, luis = sesiones()
    sufijo = datetime.now().strftime("%H%M%S%f")
    p = ProyectoDAO.insertar(Proyecto(f"Prueba U4 {sufijo}", "Casos mínimos", date(2026, 11, 1)))
    ProyectoDAO.asignar(ana.empleado_id, p.id)
    ProyectoDAO.asignar(luis.empleado_id, p.id)
    print(f"Motor: {obtener_motor()} {version_motor()} · proyecto de prueba ID {p.id}\n")

    r_ana = tiempo.registrar_horas(ana, p.id, FECHA, 2, "Tarea de Ana")
    r_luis = tiempo.registrar_horas(luis, p.id, FECHA, 4, "Tarea de Luis")
    caso("Registro inicial pendiente", "Los dos registros nacen pendientes",
         estado(r_ana.id) == "pendiente" == estado(r_luis.id), "pendiente / pendiente")

    ok1, m1 = lanza(PermissionError, lambda: tiempo.aprobar_registro(ana, r_luis.id))
    ok2, m2 = lanza(ValueError, lambda: tiempo.corregir_rechazado(ana, r_luis.id, FECHA, 9))
    caso("Acceso y propietario", "Empleado no aprueba ni modifica registros ajenos; BD sin cambios",
         ok1 and ok2 and estado(r_luis.id) == "pendiente" and
         RegistroTiempoDAO.buscar_por_id(r_luis.id).horas == 4.0,
         f"aprobar: {m1} | corregir ajeno: {m2}")

    ok, m = lanza(ValueError, lambda: tiempo.rechazar_registro(admin, r_luis.id, "  "))
    caso("Rechazo exige motivo", "Sin motivo se rechaza la operación",
         ok and estado(r_luis.id) == "pendiente", m)

    tiempo.rechazar_registro(admin, r_luis.id, "Horas sin respaldo")
    vistos, _ = tiempo.mis_horas(luis)
    propio = next(r for r in vistos if r.id == r_luis.id)
    caso("Rechazo visible con motivo", "El dueño ve estado y motivo",
         propio.estado == "rechazado" and propio.motivo_rechazo == "Horas sin respaldo",
         f"{propio.estado} / {propio.motivo_rechazo}")

    ok, m = lanza(ValueError, lambda: proy.cerrar_proyecto(admin, p.id))
    caso("Proyecto con pendientes", "El cierre se rechaza y el proyecto sigue activo",
         ok and not ProyectoDAO.buscar_por_id(p.id).esta_cerrado, m)
    ok, m = lanza(PermissionError, lambda: proy.cerrar_proyecto(ana, p.id))
    caso("Cierre solo administrador", "Empleado no puede cerrar", ok, m)

    tiempo.corregir_rechazado(luis, r_luis.id, FECHA, 3, "Corregido")
    corregido = RegistroTiempoDAO.buscar_por_id(r_luis.id)
    caso("Corrección y reenvío", "El rechazado corregido vuelve a pendiente",
         corregido.estado == "pendiente" and corregido.horas == 3.0 and corregido.motivo_rechazo == "",
         f"{corregido.estado}, {corregido.horas:g} h")

    tiempo.aprobar_registro(admin, r_ana.id)
    ok, m = lanza(ValueError, lambda: tiempo.corregir_rechazado(ana, r_ana.id, FECHA, 9))
    caso("Registro aprobado", "Se rechaza la modificación y se conserva el registro",
         ok and estado(r_ana.id) == "aprobado" and RegistroTiempoDAO.buscar_por_id(r_ana.id).horas == 2.0, m)

    tiempo.rechazar_registro(admin, r_luis.id, "Duplicado")
    _, resumen = tiempo.resumen_proyecto(admin, p.id)
    total = sum(h for _, h in resumen)
    caso("Resumen solo aprobadas", "Suma solo aprobadas (Ana 2 h); rechazadas no suman",
         dict(resumen) == {"Ana Lopez": 2.0, "Luis Perez": 0.0} and total == 2.0,
         f"{resumen} total {total:g}")

    proy.cerrar_proyecto(admin, p.id)
    caso("Cierre válido", "Sin pendientes el admin cierra (con rechazados)",
         ProyectoDAO.buscar_por_id(p.id).esta_cerrado, "estado cerrado")

    bloqueos = [
        lanza(ValueError, lambda: tiempo.registrar_horas(ana, p.id, FECHA, 1)),
        lanza(ValueError, lambda: tiempo.corregir_rechazado(luis, r_luis.id, FECHA, 1)),
        lanza(ValueError, lambda: tiempo.aprobar_registro(admin, r_luis.id)),
        lanza(ValueError, lambda: proy.quitar_empleado(admin, ana.empleado_id, p.id)),
        lanza(ValueError, lambda: proy.eliminar_proyecto(admin, p.id)),
    ]
    caso("Después del cierre", "Se bloquean altas, correcciones, revisiones, cambios de equipo y borrado",
         all(b[0] for b in bloqueos) and estado(r_luis.id) == "rechazado",
         f"{sum(b[0] for b in bloqueos)}/5 bloqueos")
    _, resumen2 = tiempo.resumen_proyecto(admin, p.id)
    caso("Consultas tras el cierre", "Resumen y horas siguen disponibles",
         dict(resumen2) == {"Ana Lopez": 2.0, "Luis Perez": 0.0}, str(resumen2))

    ok, m = lanza(PermissionError, lambda: tiempo.resumen_proyecto(ana, p.id))
    caso("Resumen solo administrador", "Empleado recibe permiso denegado", ok, m)

    extra = (f"\n\nPara comprobar el reinicio: `py prueba_u4_motores.py --reinicio {p.id}`\n")
    guardar_evidencia(extra)
    print(f"\nReinicio: cierra esta ventana, abre otra y ejecuta: py prueba_u4_motores.py --reinicio {p.id}")
    return 0 if all(f[3] == "OK" for f in filas) else 1


def reinicio(id_proyecto):
    admin, ana, luis = sesiones()
    proyecto = ProyectoDAO.buscar_por_id(id_proyecto)
    if proyecto is None:
        print("No existe ese proyecto en esta BD.")
        return 1
    _, resumen = tiempo.resumen_proyecto(admin, id_proyecto)
    luis_regs, _ = tiempo.mis_horas(luis)
    luis_reg = next((r for r in luis_regs if r.proyecto.id == id_proyecto), None)
    caso("Reinicio: proyecto sigue cerrado", "estado cerrado", proyecto.esta_cerrado, proyecto.estado)
    caso("Reinicio: totales recuperados", "Ana 2 h, Luis 0 h, total 2",
         dict(resumen) == {"Ana Lopez": 2.0, "Luis Perez": 0.0}, str(resumen))
    caso("Reinicio: decisión y motivo conservados", "rechazado con motivo 'Duplicado'",
         luis_reg is not None and luis_reg.estado == "rechazado" and luis_reg.motivo_rechazo == "Duplicado"
         and luis_reg.revisado_por == admin.empleado_id and luis_reg.fecha_revision is not None,
         f"{luis_reg.estado} / {luis_reg.motivo_rechazo} / revisor {luis_reg.revisado_por} / {luis_reg.fecha_revision}")
    guardar_evidencia(sufijo="_reinicio")
    return 0 if all(f[3] == "OK" for f in filas) else 1


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "--reinicio":
        sys.exit(reinicio(int(sys.argv[2])))
    sys.exit(corrida())
