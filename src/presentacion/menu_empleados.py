# presentacion/menu_empleados.py
from dominio.reporte import ReporteEmpleados, ReportePorDepartamento
from empleado import Empleado
from persistencia.conexion import ErrorIntegridad
from presentacion.comun import (confirmar, ejecutar_seguro, leer_opcional,
                                leer_validado, solicitar_id)
from presentacion.menu_indicadores import menu_indicadores
from presentacion.menu_proyectos import menu_proyectos
from presentacion.menu_tiempo import menu_tiempo


from servicios import empleados as servicio
from servicios.permisos import exigir_admin


# ---------- entradas con reintento solo del campo incorrecto ----------
def solicitar_nombre():
    return leer_validado("Nombre", Empleado.validar_nombre)


def solicitar_correo():
    return leer_validado("Correo", Empleado.validar_correo)


def mostrar_empleado(empleado):
    departamento = empleado.departamento.nombre if empleado.departamento else "(sin departamento)"
    print(f"{empleado.id} | {empleado.nombre} | {empleado.correo} | {departamento}")

def mostrar_ficha(empleado):
    """Todos los atributos del empleado (según el diagrama UML)."""
    departamento = empleado.departamento.nombre if empleado.departamento else "(sin departamento)"
    print(f"ID: {empleado.id}")
    print(f"Nombre: {empleado.nombre}")
    print(f"Correo: {empleado.correo}")
    print(f"Dirección: {empleado.direccion or '(sin dato)'}")
    print(f"Teléfono: {empleado.telefono or '(sin dato)'}")
    print(f"Inicio de contrato: {empleado.fecha_inicio_contrato.isoformat()}")
    print(f"Salario: {empleado.salario:,.0f}")
    print(f"Departamento: {departamento}")

# ---------- CRUD de empleados (solo admin: el servicio lo exige) ----------
def crear_empleado(usuario):
    exigir_admin(usuario)
    nombre = solicitar_nombre()
    if nombre is None:
        print("Registro cancelado.")
        return
    while True:
        correo = solicitar_correo()
        if correo is None:
            print("Registro cancelado.")
            return
        # Datos opcionales: Enter los deja vacíos (o con el valor por defecto).
        direccion = leer_opcional("Dirección", Empleado.validar_direccion, "")
        telefono = leer_opcional("Teléfono", Empleado.validar_telefono, "")
        fecha = leer_opcional("Inicio de contrato AAAA-MM-DD", Empleado.validar_fecha, None)
        salario = leer_opcional("Salario", Empleado.validar_salario, 0.0)
        try:
            empleado = servicio.registrar_empleado(
                usuario, nombre, correo, direccion=direccion, telefono=telefono,
                fecha_inicio_contrato=fecha, salario=salario)
        except ValueError as error:          # por ejemplo, correo repetido
            print(f"{error} Prueba con otro correo.")
        else:
            print(f"Empleado registrado. ID: {empleado.id}")
            return


def listar_empleados(usuario):
    exigir_admin(usuario)   # primera instrucción de una acción administrativa
    empleados = servicio.listar_empleados(usuario)
    if not empleados:
        print("No hay empleados registrados.")
        return
    for e in empleados:
        mostrar_empleado(e)


def buscar_empleado(usuario):
    exigir_admin(usuario)   # primera instrucción de una acción administrativa
    empleado = servicio.buscar_empleado(usuario, solicitar_id())
    if empleado is None:
        print("No existe un empleado con ese ID.")
    else:
        mostrar_ficha(empleado)


CAMPOS_EDITABLES = {
    "1": ("nombre", "Nombre", Empleado.validar_nombre),
    "2": ("correo", "Correo", Empleado.validar_correo),
    "3": ("direccion", "Dirección", Empleado.validar_direccion),
    "4": ("telefono", "Teléfono", Empleado.validar_telefono),
    "5": ("salario", "Salario", Empleado.validar_salario),
    "6": ("fecha_inicio_contrato", "Inicio de contrato AAAA-MM-DD", Empleado.validar_fecha),
}


def actualizar_empleado(usuario):
    exigir_admin(usuario)
    empleado = servicio.buscar_empleado(usuario, solicitar_id())
    if empleado is None:
        print("No existe un empleado con ese ID.")
        return
    mostrar_ficha(empleado)
    print("¿Qué dato quieres cambiar?")
    for numero, (_, etiqueta, _) in CAMPOS_EDITABLES.items():
        print(f"{numero}. {etiqueta}")
    opcion = input("Opción (Enter para cancelar): ").strip()
    if not opcion:
        print("Actualización cancelada.")
        return
    if opcion not in CAMPOS_EDITABLES:
        print("Elige una opción de la lista.")
        return
    campo, etiqueta, validador = CAMPOS_EDITABLES[opcion]
    nuevo = leer_validado(etiqueta, validador)
    if nuevo is None:
        print("Actualización cancelada.")
        return
    if nuevo == getattr(empleado, campo):
        print("El dato es el mismo; no hay cambios.")
        return
    try:
        filas = servicio.actualizar_empleado(usuario, empleado, **{campo: nuevo})
    except ValueError as error:
        print(f"No se actualizó: {error}")
        return
    if filas == 1:
        print("Dato actualizado correctamente.")
    else:
        print("Vuelve a consultar el estado del empleado.")


def eliminar_empleado(usuario):
    exigir_admin(usuario)   # primera instrucción de una acción administrativa
    empleado = servicio.buscar_empleado(usuario, solicitar_id())
    if empleado is None:
        print("No existe un empleado con ese ID.")
        return
    mostrar_empleado(empleado)
    if not confirmar(f"¿Eliminar a {empleado.nombre}?"):
        print("Eliminación cancelada. El registro se conserva.")
        return
    try:
        filas = servicio.eliminar_empleado(usuario, empleado.id)
    except ErrorIntegridad:
        # Una IntegrityError al borrar NO significa "correo duplicado":
        # aquí significa que otra tabla (por ejemplo usuario) referencia al empleado.
        print("No se puede eliminar: el empleado tiene registros relacionados "
              "(por ejemplo, una cuenta de usuario).")
        return
    if filas == 1:
        print("Empleado eliminado.")
    else:
        print("Vuelve a consultar el estado del empleado.")


# ---------- departamentos ----------
def crear_departamento(usuario):
    exigir_admin(usuario)   # primera instrucción de una acción administrativa
    nombre = input("Nombre del departamento: ")
    descripcion = input("Descripción (opcional): ")
    try:
        departamento = servicio.crear_departamento(usuario, nombre, descripcion)
    except ValueError as error:
        print(f"No se creó el departamento: {error}")
    else:
        print(f"Departamento registrado con id {departamento.id}")


def seleccionar_departamento(usuario):
    exigir_admin(usuario)   # primera instrucción de una acción administrativa
    departamentos = servicio.listar_departamentos(usuario)
    if not departamentos:
        print("No hay departamentos registrados.")
        return None
    for d in departamentos:
        print(f"{d.id} | {d.nombre}")
    id_dep = solicitar_id("ID del departamento: ")
    for d in departamentos:
        if d.id == id_dep:
            return d
    print("No existe ese departamento.")
    return None


def asignar_departamento(usuario):
    exigir_admin(usuario)   # primera instrucción de una acción administrativa
    empleado = servicio.buscar_empleado(usuario, solicitar_id())
    if empleado is None:
        print("No existe ese empleado.")
        return
    departamento = seleccionar_departamento(usuario)
    if departamento is None:
        return
    filas = servicio.asignar_departamento(usuario, empleado, departamento)
    if filas == 1:
        print("Asignación guardada.")
    else:
        print("Consulta nuevamente para comprobar el resultado.")


def mostrar_departamento(usuario):
    exigir_admin(usuario)   # primera instrucción de una acción administrativa
    id_dep = solicitar_id("ID del departamento: ")
    departamento = servicio.consultar_departamento(usuario, id_dep)
    if departamento is None:
        print("No existe ese departamento.")
        return
    print(departamento.nombre)
    if not departamento.empleados:
        print("Este departamento no tiene empleados.")
    for empleado in departamento.empleados:
        print(f"{empleado.id}: {empleado.nombre}")


# ---------- reportes: polimorfismo ----------
def imprimir_reportes(empleados, departamento):
    reportes = [
        ReporteEmpleados(empleados),
        ReportePorDepartamento(departamento),
    ]
    for reporte in reportes:
        print(reporte.generar())     # misma llamada, cada objeto responde a su manera
        print()


def mostrar_reportes(usuario):
    exigir_admin(usuario)   # primera instrucción de una acción administrativa
    id_dep = solicitar_id("ID del departamento para el reporte: ")
    empleados, departamento = servicio.datos_para_reportes(usuario, id_dep)
    if departamento is None:
        print("No existe ese departamento.")
        return
    imprimir_reportes(empleados, departamento)


# ---------- opciones para cualquier sesión ----------
def mi_ficha(usuario):
    empleado = servicio.consultar_mi_ficha(usuario)
    if empleado is None:
        print("No se encontró tu ficha de empleado.")
    else:
                mostrar_ficha(empleado)


def abrir_indicadores(usuario):
    menu_indicadores(usuario)


def abrir_proyectos(usuario):
    menu_proyectos(usuario)


def abrir_tiempo(usuario):
    menu_tiempo(usuario)


def ver_departamentos(usuario):
    exigir_admin(usuario)
    departamentos = servicio.listar_departamentos(usuario)
    if not departamentos:
        print("No hay departamentos registrados.")
        return
    for d in departamentos:
        print(f"{d.id} | {d.nombre} | {d.descripcion or '(sin descripción)'}")


def eliminar_departamento(usuario):
    exigir_admin(usuario)
    departamento = servicio.consultar_departamento(usuario, solicitar_id("ID del departamento: "))
    if departamento is None:
        print("No existe ese departamento.")
        return
    print(f"{departamento.nombre} ({len(departamento.empleados)} empleado(s))")
    if not confirmar(f"¿Eliminar el departamento {departamento.nombre}?"):
        print("Eliminación cancelada. El registro se conserva.")
        return
    try:
        filas = servicio.eliminar_departamento(usuario, departamento.id)
    except ErrorIntegridad:
        print("No se puede eliminar: el departamento tiene empleados. Reasígnalos primero.")
        return
    print("Departamento eliminado." if filas == 1 else "Vuelve a consultar el estado del departamento.")


def opciones():
    from presentacion.menu_usuario import crear_cuenta
    # ---------- menú principal según el tipo de usuario ----------
    return  {
        "1": ("Registrar empleado", crear_empleado),
        "2": ("Listar empleados", listar_empleados),
        "3": ("Buscar empleado por ID", buscar_empleado),
        "4": ("Actualizar datos de un empleado", actualizar_empleado),
        "5": ("Eliminar empleado", eliminar_empleado),
        "6": ("Asignar departamento a un empleado", asignar_departamento),
        "7": ("Mostrar reportes", mostrar_reportes),
        "8": ("Consultar departamento con sus empleados", mostrar_departamento),
        "9": ("Crear departamento", crear_departamento),
        "10": ("Crear cuenta de usuario", crear_cuenta),
        "11": ("Indicadores (UF / dólar)", abrir_indicadores),
        "12": ("Mi ficha", mi_ficha),
        "13": ("Listar departamentos", ver_departamentos),
        "14": ("Eliminar departamento", eliminar_departamento),
        "15": ("Proyectos", abrir_proyectos),
        "16": ("Registro de tiempo de trabajo", abrir_tiempo),
    }
OPCIONES_EMPLEADO = ("11", "12", "16")


def opciones_visibles(usuario):
    OPCIONES = opciones()
    if getattr(usuario, "rol", None) == "admin":
        return list(OPCIONES)
    return list(OPCIONES_EMPLEADO)


def menu_empleados(usuario):
    OPCIONES = opciones()
    while True:
        print(f"\n=== EcoTech · {usuario.nombre_usuario} ({usuario.rol}) ===")
        for numero in opciones_visibles(usuario):
            print(f"{numero}. {OPCIONES[numero][0]}")
        print("0. Cerrar sesión")
        opcion = input("Opción: ").strip()
        if opcion == "0":
            break
        if opcion in OPCIONES:
            # Ocultar una opción no basta: si un empleado escribe "5", el SERVICIO
            # la rechaza con PermissionError antes de tocar la BD.
            ejecutar_seguro(OPCIONES[opcion][1], usuario)
        else:
            print("Elige una opción del menú.")
