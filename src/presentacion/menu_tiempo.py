# presentacion/menu_tiempo.py
from datetime import date

from presentacion.comun import ejecutar_seguro, leer_opcional, leer_validado, solicitar_id
from dominio.registro_tiempo import RegistroTiempo
from servicios import tiempo as servicio
from servicios.permisos import exigir_admin

ESTADO_TEXTO = {
    RegistroTiempo.PENDIENTE: "pendiente",
    RegistroTiempo.APROBADO: "aprobado",
    RegistroTiempo.RECHAZADO: "rechazado",
}


def registrar_horas(usuario):
    proyectos = servicio.mis_proyectos(usuario)
    if not proyectos:
        print("No estás asignado a ningún proyecto.")
        return
    for p in proyectos:
        print(f"{p.id} | {p.nombre} | {'cerrado' if p.esta_cerrado else 'activo'}")
    id_proyecto = solicitar_id("ID del proyecto: ")
    horas = leer_validado("Horas trabajadas", RegistroTiempo.validar_horas)
    if horas is None:
        print("Registro cancelado.")
        return
    fecha = leer_opcional("Fecha AAAA-MM-DD (hoy)", RegistroTiempo.validar_fecha, date.today())
    descripcion = leer_opcional("Descripción", RegistroTiempo.validar_descripcion, "")
    try:
        registro = servicio.registrar_horas(usuario, id_proyecto, fecha, horas, descripcion)
    except ValueError as error:
        print(f"No se registró: {error}")
        return
    print(f"Horas registradas como pendientes. ID: {registro.id}")


def ver_mis_horas(usuario):
    registros, total = servicio.mis_horas(usuario)
    if not registros:
        print("Aún no tienes horas registradas.")
        return
    for r in registros:
        linea = (f"{r.id} | {r.fecha.isoformat()} | {r.proyecto.nombre} | "
                 f"{r.horas:g} h | {ESTADO_TEXTO[r.estado]}")
        if r.estado == RegistroTiempo.RECHAZADO:
            linea += f" | motivo: {r.motivo_rechazo}"
        print(linea)
    print(f"Total aprobado: {total:g} horas")


def corregir_rechazado(usuario):
    registros, _ = servicio.mis_horas(usuario)
    rechazados = [r for r in registros if r.estado == RegistroTiempo.RECHAZADO]
    if not rechazados:
        print("No tienes registros rechazados.")
        return
    for r in rechazados:
        print(f"{r.id} | {r.fecha.isoformat()} | {r.proyecto.nombre} | "
              f"{r.horas:g} h | motivo: {r.motivo_rechazo}")
    id_registro = solicitar_id("ID del registro a corregir: ")
    original = next((r for r in rechazados if r.id == id_registro), None)
    if original is None:
        print("Ese ID no corresponde a uno de tus registros rechazados.")
        return
    horas = leer_validado("Nuevas horas", RegistroTiempo.validar_horas)
    if horas is None:
        print("Corrección cancelada.")
        return
    fecha = leer_opcional("Nueva fecha AAAA-MM-DD", RegistroTiempo.validar_fecha, original.fecha)
    descripcion = leer_opcional("Nueva descripción", RegistroTiempo.validar_descripcion,
                                original.descripcion)
    try:
        servicio.corregir_rechazado(usuario, id_registro, fecha, horas, descripcion)
    except ValueError as error:
        print(f"No se corrigió: {error}")
        return
    print("Registro corregido y reenviado a revisión (pendiente).")


def revisar_pendientes(usuario):
    exigir_admin(usuario)   # primera instrucción de una acción administrativa
    pendientes = servicio.listar_pendientes(usuario)
    if not pendientes:
        print("No hay registros pendientes en proyectos activos.")
        return
    for id_r, empleado, proyecto, fecha, horas, descripcion in pendientes:
        print(f"{id_r} | {empleado} | {proyecto} | {fecha} | {horas:g} h | {descripcion}")
    id_registro = solicitar_id("ID del registro a revisar: ")
    opcion = input("1. Aprobar  2. Rechazar  0. Volver: ").strip()
    try:
        if opcion == "1":
            servicio.aprobar_registro(usuario, id_registro)
            print("Registro aprobado.")
        elif opcion == "2":
            motivo = leer_validado("Motivo del rechazo", RegistroTiempo.validar_motivo)
            if motivo is None:
                print("Rechazo cancelado.")
                return
            servicio.rechazar_registro(usuario, id_registro, motivo)
            print("Registro rechazado. El empleado puede corregirlo y reenviarlo.")
        else:
            print("Revisión cancelada.")
    except ValueError as error:
        print(f"No se revisó: {error}")


def ver_resumen(usuario):
    exigir_admin(usuario)
    proyecto, filas = servicio.resumen_proyecto(usuario, solicitar_id("ID del proyecto: "))
    if proyecto is None:
        print("No existe ese proyecto.")
        return
    print(f"{proyecto.nombre} ({proyecto.estado})")
    if not filas:
        print("Este proyecto no tiene empleados asignados.")
    for nombre, total in filas:
        print(f"{nombre}: {total:g} h aprobadas")
    print(f"Total aprobado del proyecto: {sum(total for _, total in filas):g} horas")


OPCIONES = {
    "1": ("Registrar horas trabajadas", registrar_horas),
    "2": ("Ver mis horas y su estado", ver_mis_horas),
    "3": ("Corregir un registro rechazado y reenviarlo", corregir_rechazado),
    "4": ("Revisar registros pendientes (solo administrador)", revisar_pendientes),
    "5": ("Resumen de horas aprobadas por proyecto (solo administrador)", ver_resumen),
}
SOLO_ADMIN = {"4", "5"}


def menu_tiempo(usuario):
    while True:
        print("\n--- Registro de tiempo ---")
        for numero, (texto, _) in OPCIONES.items():
            if numero in SOLO_ADMIN and getattr(usuario, "rol", None) != "admin":
                continue          # se oculta, pero el servicio igual la rechaza
            print(f"{numero}. {texto}")
        print("0. Volver")
        opcion = input("Opción: ").strip()
        if opcion == "0":
            break
        if opcion in OPCIONES:
            ejecutar_seguro(OPCIONES[opcion][1], usuario)
        else:
            print("Elige una opción del menú.")
