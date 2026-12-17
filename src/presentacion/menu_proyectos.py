# presentacion/menu_proyectos.py
from dominio.proyecto import Proyecto
from persistencia.conexion import ErrorIntegridad
from presentacion.comun import (confirmar, ejecutar_seguro, leer_opcional,
                                leer_validado, solicitar_id)
from servicios import proyectos as servicio
from servicios.permisos import exigir_admin


def crear_proyecto(usuario):
    exigir_admin(usuario)
    nombre = leer_validado("Nombre del proyecto", Proyecto.validar_nombre)
    if nombre is None:
        print("Registro cancelado.")
        return
    descripcion = leer_opcional("Descripción", Proyecto.validar_descripcion, "")
    from empleado import Empleado
    fecha = leer_opcional("Inicio AAAA-MM-DD", Empleado.validar_fecha, None)
    proyecto = servicio.crear_proyecto(usuario, nombre, descripcion, fecha)
    print(f"Proyecto registrado. ID: {proyecto.id}")


def listar_proyectos(usuario):
    exigir_admin(usuario)
    proyectos = servicio.listar_proyectos(usuario)
    if not proyectos:
        print("No hay proyectos registrados.")
        return
    for p in proyectos:
        print(f"{p.id} | {p.nombre} | inicio: {p.fecha_inicio.isoformat()} | {p.estado}")


def ver_proyecto(usuario):
    exigir_admin(usuario)
    proyecto = servicio.consultar_proyecto(usuario, solicitar_id("ID del proyecto: "))
    if proyecto is None:
        print("No existe ese proyecto.")
        return
    print(f"{proyecto.nombre} (inicio: {proyecto.fecha_inicio.isoformat()})")
    if proyecto.descripcion:
        print(proyecto.descripcion)
    if not proyecto.empleados:
        print("Este proyecto no tiene empleados asignados.")
    for empleado in proyecto.empleados:
        print(f"{empleado.id}: {empleado.nombre}")


def eliminar_proyecto(usuario):
    exigir_admin(usuario)
    proyecto = servicio.consultar_proyecto(usuario, solicitar_id("ID del proyecto: "))
    if proyecto is None:
        print("No existe ese proyecto.")
        return
    print(f"{proyecto.nombre} ({len(proyecto.empleados)} empleado(s) asignado(s))")
    if not confirmar(f"¿Eliminar el proyecto {proyecto.nombre}?"):
        print("Eliminación cancelada. El registro se conserva.")
        return
    try:
        filas = servicio.eliminar_proyecto(usuario, proyecto.id)
    except ValueError as error:
        print(f"No se eliminó: {error}")
        return
    except ErrorIntegridad:
        print("No se puede eliminar: el proyecto tiene empleados asignados "
              "(o registros de tiempo). Quita primero esas relaciones.")
        return
    print("Proyecto eliminado." if filas == 1 else "Vuelve a consultar el estado del proyecto.")


def asignar_empleado(usuario):
    exigir_admin(usuario)
    id_empleado = solicitar_id("ID del empleado: ")
    id_proyecto = solicitar_id("ID del proyecto: ")
    try:
        asignado = servicio.asignar_empleado(usuario, id_empleado, id_proyecto)
    except ValueError as error:
        print(error)
        return
    if asignado:
        print("Empleado asignado al proyecto.")
    else:
        print("Ese empleado ya estaba asignado a este proyecto; no se duplicó.")


def quitar_empleado(usuario):
    exigir_admin(usuario)
    id_empleado = solicitar_id("ID del empleado: ")
    id_proyecto = solicitar_id("ID del proyecto: ")
    try:
        quitado = servicio.quitar_empleado(usuario, id_empleado, id_proyecto)
    except ValueError as error:
        print(error)
        return
    if quitado:
        print("Empleado quitado del proyecto.")
    else:
        print("Ese empleado no estaba asignado a este proyecto.")


def cerrar_proyecto(usuario):
    exigir_admin(usuario)
    id_proyecto = solicitar_id("ID del proyecto: ")
    if not confirmar("¿Cerrar el proyecto? Ya no admitirá registros ni cambios de horas"):
        print("Cierre cancelado.")
        return
    try:
        servicio.cerrar_proyecto(usuario, id_proyecto)
    except ValueError as error:
        print(f"No se cerró: {error}")
        return
    print("Proyecto cerrado. Sus datos y totales quedan disponibles para consulta.")


OPCIONES = {
    "1": ("Crear proyecto", crear_proyecto),
    "2": ("Listar proyectos", listar_proyectos),
    "3": ("Ver proyecto con sus empleados", ver_proyecto),
    "4": ("Asignar empleado a proyecto", asignar_empleado),
    "5": ("Quitar empleado de proyecto", quitar_empleado),
    "6": ("Eliminar proyecto", eliminar_proyecto),
    "7": ("Cerrar proyecto (solo administrador)", cerrar_proyecto),
}


def menu_proyectos(usuario):
    exigir_admin(usuario)      # un empleado que escriba esta opción a mano es rechazado
    while True:
        print("\n--- Proyectos ---")
        for numero, (texto, _) in OPCIONES.items():
            print(f"{numero}. {texto}")
        print("0. Volver")
        opcion = input("Opción: ").strip()
        if opcion == "0":
            break
        if opcion in OPCIONES:
            ejecutar_seguro(OPCIONES[opcion][1], usuario)
        else:
            print("Elige una opción del menú.")
