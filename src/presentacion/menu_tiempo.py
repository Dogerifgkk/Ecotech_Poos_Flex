# presentacion/menu_tiempo.py
from datetime import date

from presentacion.comun import ejecutar_seguro, leer_opcional, leer_validado, solicitar_id
from dominio.registro_tiempo import RegistroTiempo
from servicios import tiempo as servicio
from servicios.permisos import exigir_admin


def registrar_horas(usuario):
    proyectos = servicio.mis_proyectos(usuario)
    if not proyectos:
        print("No estás asignado a ningún proyecto.")
        return
    for p in proyectos:
        print(f"{p.id} | {p.nombre}")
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
    print(f"Horas registradas. ID: {registro.id}")


def ver_mis_horas(usuario):
    registros, total = servicio.mis_horas(usuario)
    if not registros:
        print("Aún no tienes horas registradas.")
        return
    for r in registros:
        print(f"{r.fecha.isoformat()} | {r.proyecto.nombre} | {r.horas:g} h | {r.descripcion}")
    print(f"Total: {total:g} horas")


def ver_horas_proyecto(usuario):
    exigir_admin(usuario)   # primera instrucción de una acción administrativa
    proyecto, filas = servicio.horas_de_proyecto(usuario, solicitar_id("ID del proyecto: "))
    if proyecto is None:
        print("No existe ese proyecto.")
        return
    print(proyecto.nombre)
    if not filas:
        print("Este proyecto no tiene horas registradas.")
    for nombre, total in filas:
        print(f"{nombre}: {total:g} h")


OPCIONES = {
    "1": ("Registrar horas trabajadas", registrar_horas),
    "2": ("Ver mis horas", ver_mis_horas),
    "3": ("Horas por proyecto (solo administrador)", ver_horas_proyecto),
}


def menu_tiempo(usuario):
    while True:
        print("\n--- Registro de tiempo ---")
        for numero, (texto, _) in OPCIONES.items():
            if numero == "3" and getattr(usuario, "rol", None) != "admin":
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
